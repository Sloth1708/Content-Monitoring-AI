import io
import uuid
from fastapi import APIRouter, File, HTTPException, UploadFile, Request

from PIL import Image, UnidentifiedImageError

from app.schemas.moderation import ModerationResponse
from app.services.content_safety import predict_image

router = APIRouter(tags=["moderation"])

ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/gif",
    "image/bmp",
}

@router.post("/moderate/image", response_model=ModerationResponse)
async def moderate_image(request: Request, image: UploadFile = File(...)):
    request_id = f"req_{uuid.uuid4().hex}"
    request.state.request_id = request_id

    usage_details = {
        "filename": image.filename,
        "content_type": image.content_type,
    }
    request.state.usage_details = usage_details

    if image.content_type not in ALLOWED_CONTENT_TYPES:
        usage_details["error"] = "unsupported_media_type"
        raise HTTPException(
            status_code=415,
            detail={
                "error": "unsupported_media_type",
                "message": f"Unsupported content type: {image.content_type}",
                "request_id": request_id,
            },
        )

    data = await image.read()
    usage_details["file_size_bytes"] = len(data)

    if not data:
        usage_details["error"] = "empty_file"
        raise HTTPException(
            status_code=400,
            detail={
                "error": "empty_file",
                "message": "The uploaded image is empty.",
                "request_id": request_id,
            },
        )

    try:
        pil_image = Image.open(io.BytesIO(data))
        pil_image.load()
    except (UnidentifiedImageError, OSError):
        usage_details["error"] = "invalid_image"
        raise HTTPException(
            status_code=400,
            detail={
                "error": "invalid_image",
                "message": "The uploaded file is not a valid image.",
                "request_id": request_id,
            },
        )

    try:
        result = predict_image(pil_image)
        usage_details["label"] = result.get("label")
    except Exception as exc:
        usage_details["error"] = "inference_error"
        raise HTTPException(
            status_code=500,
            detail={
                "error": "inference_error",
                "message": str(exc),
                "request_id": request_id,
            },
        )

    return ModerationResponse(
        success=True,
        request_id=request_id,
        result=result,
    )

