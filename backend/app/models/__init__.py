"""Import all models so `Base.metadata` is complete before `create_all`."""

from app.models.analysis import Analysis
from app.models.camera import CameraSession, SessionPerson
from app.models.category import Category
from app.models.face import Face
from app.models.person import Person
from app.models.reference_image import ReferenceImage
from app.models.setting import Setting
from app.models.video import VideoAnalysis, VideoBox, VideoFrame, VideoPerson

__all__ = [
    "Analysis",
    "CameraSession",
    "Category",
    "Face",
    "Person",
    "ReferenceImage",
    "SessionPerson",
    "Setting",
    "VideoAnalysis",
    "VideoBox",
    "VideoFrame",
    "VideoPerson",
]
