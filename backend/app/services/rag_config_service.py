from sqlalchemy.orm import Session

from app.config import settings
from app.models.rag_config import RAGConfig
from app.schemas.evaluation import RAGConfigUpdate


class RAGConfigService:
    @staticmethod
    def _sync_settings(cfg: RAGConfig) -> None:
        settings.SIMILARITY_THRESHOLD = float(cfg.cosine_threshold)
        settings.TOP_K = int(cfg.top_k)
        settings.CHUNK_SIZE = int(cfg.chunk_size)
        settings.CHUNK_OVERLAP = int(cfg.chunk_overlap)

    @staticmethod
    def get_config(db: Session) -> RAGConfig:
        cfg = db.query(RAGConfig).filter(RAGConfig.id == 1).first()
        if not cfg:
            cfg = RAGConfig(
                id=1,
                cosine_threshold=float(settings.SIMILARITY_THRESHOLD),
                top_k=int(settings.TOP_K),
                chunk_size=int(settings.CHUNK_SIZE),
                chunk_overlap=int(settings.CHUNK_OVERLAP),
            )
            db.add(cfg)
            db.commit()
            db.refresh(cfg)
        RAGConfigService._sync_settings(cfg)
        return cfg

    @staticmethod
    def update_config(db: Session, req: RAGConfigUpdate) -> RAGConfig:
        cfg = RAGConfigService.get_config(db)
        if req.cosine_threshold is not None:
            cfg.cosine_threshold = round(float(req.cosine_threshold), 4)
        if req.top_k is not None:
            cfg.top_k = int(req.top_k)
        if req.chunk_size is not None:
            cfg.chunk_size = int(req.chunk_size)
        if req.chunk_overlap is not None:
            cfg.chunk_overlap = min(int(req.chunk_overlap), max(20, cfg.chunk_size // 2))
        elif req.chunk_size is not None and cfg.chunk_overlap > cfg.chunk_size // 2:
            cfg.chunk_overlap = max(20, cfg.chunk_size // 2)

        db.commit()
        db.refresh(cfg)
        RAGConfigService._sync_settings(cfg)
        return cfg
