from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Request
from fastapi.responses import FileResponse
import os
import uuid
import shutil
import json
import traceback
from typing import Optional, Dict, Any

from app.core.parser import DocumentParser
from app.core.detector import AIGCDetector
from app.core.usage_tracker import usage_tracker
from app.utils.pdf_generator import ReportGenerator

router = APIRouter()

# 简单的内存存储（生产环境应该用数据库）
results_cache: Dict[str, dict] = {}


@router.post("/detect")
async def detect_document(
    request: Request,
    file: UploadFile = File(...),
    target_aigc_rate: Optional[float] = Form(None),
    watermark_name: Optional[str] = Form("智心")
):
    """
    上传文档并进行AIGC检测
    """
    print(f"[检测] 开始处理文件: {file.filename}")
    print(f"[检测] 目标AIGC率: {target_aigc_rate}%")
    
    # 验证文件类型
    allowed_extensions = {'.pdf', '.docx', '.doc', '.txt'}
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式: {file_ext}")
    
    # 生成唯一ID
    detection_id = str(uuid.uuid4())
    print(f"[检测] 生成检测ID: {detection_id}")
    
    # 确保目录存在
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("reports", exist_ok=True)
    
    # 保存上传的文件
    upload_path = f"uploads/{detection_id}{file_ext}"
    try:
        with open(upload_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        print(f"[检测] 文件已保存: {upload_path}")
    except Exception as e:
        print(f"[检测] 保存文件失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"保存文件失败: {str(e)}")
    
    try:
        # 解析文档
        print("[检测] 开始解析文档...")
        parser = DocumentParser()
        text_content = parser.parse(upload_path, file_ext)
        print(f"[检测] 文档解析完成，字数: {len(text_content)}")
        
        # 进行"检测"
        print("[检测] 开始AIGC检测...")
        detector = AIGCDetector()
        detection_result = detector.analyze(text_content, target_aigc_rate)
        # 添加文件名到检测结果
        detection_result['filename'] = file.filename
        print(f"[检测] 检测完成，AIGC率: {detection_result.get('aigc_rate')}%")
        
        # 生成PDF报告（支持自定义水印）
        print(f"[检测] 开始生成PDF报告，水印: {watermark_name}...")
        report_gen = ReportGenerator()
        report_path = report_gen.generate(detection_result, text_content, detection_id, watermark_name)
        print(f"[检测] PDF报告生成完成: {report_path}")
        
        # 获取客户端信息
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "")
        
        # 记录使用次数（后台统计）
        usage_tracker.record_detection(
            filename=file.filename,
            word_count=detection_result.get("word_count", 0),
            aigc_rate=detection_result.get("aigc_rate", 0),
            client_ip=client_ip,
            user_agent=user_agent
        )
        
        # 保存结果到缓存
        results_cache[detection_id] = {
            "detection_id": detection_id,
            "filename": file.filename,
            "aigc_rate": detection_result.get("aigc_rate", 0),
            "risk_level": detection_result.get("risk_level", ""),
            "confidence": detection_result.get("confidence", 0),
            "word_count": detection_result.get("word_count", 0),
            "sentence_count": detection_result.get("sentence_count", 0),
            "suspicious_segments": detection_result.get("suspicious_segments", []),
            "metrics": detection_result.get("metrics", {}),
            "model_version": detection_result.get("model_version", ""),
            "detection_time": detection_result.get("detection_time", ""),
            "report_url": f"/reports/{detection_id}_report.pdf"
        }
        
        # 同时保存到文件（防止服务重启数据丢失）
        cache_path = f"uploads/{detection_id}_result.json"
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(results_cache[detection_id], f, ensure_ascii=False, indent=2)
        
        print(f"[检测] 处理完成，返回结果")
        
        return {
            "success": True,
            "detection_id": detection_id,
            "filename": file.filename,
            "result": detection_result,
            "report_url": f"/reports/{detection_id}_report.pdf"
        }
        
    except Exception as e:
        error_msg = f"检测失败: {str(e)}"
        error_detail = traceback.format_exc()
        print(f"[检测] 错误: {error_msg}")
        print(f"[检测] 详细错误: {error_detail}")
        raise HTTPException(status_code=500, detail=error_msg)


@router.get("/report/{detection_id}")
async def get_report(detection_id: str):
    """
    获取检测报告PDF
    """
    report_path = f"reports/{detection_id}_report.pdf"
    if not os.path.exists(report_path):
        raise HTTPException(status_code=404, detail="报告不存在")
    
    return FileResponse(report_path, media_type="application/pdf", filename=f"AIGC检测报告_{detection_id}.pdf")


@router.get("/result/{detection_id}")
async def get_result(detection_id: str):
    """
    获取检测结果数据（用于前端展示）
    """
    # 先从内存缓存查找
    if detection_id in results_cache:
        return results_cache[detection_id]
    
    # 如果内存中没有，尝试从文件加载
    cache_path = f"uploads/{detection_id}_result.json"
    if os.path.exists(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                result_data = json.load(f)
                # 加载到内存缓存
                results_cache[detection_id] = result_data
                return result_data
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"读取结果失败: {str(e)}")
    
    # 都找不到则返回404
    raise HTTPException(status_code=404, detail="检测结果不存在或已过期")
