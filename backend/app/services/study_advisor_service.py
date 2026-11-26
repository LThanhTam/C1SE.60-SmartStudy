import json
import os
import re
from collections import defaultdict
from typing import List, Dict, Any, Optional
import httpx

from app.config import settings
from app.schemas.quiz import QuestionResultItem, StudyAdviceResponse, WeakTopicItem


class StudyAdvisorService:
    """
    Analyzes student quiz performance, groups wrong/unanswered questions by topic,
    document, and page number, and generates structured personalized study recommendations.
    Includes optional LLM enrichment with guaranteed deterministic fallback.
    """

    @staticmethod
    def compute_grade_label(score_scale_10: float) -> str:
        if score_scale_10 >= 8.5:
            return "Xuất sắc"
        if score_scale_10 >= 7.0:
            return "Khá"
        if score_scale_10 >= 5.0:
            return "Trung bình"
        return "Cần ôn tập kỹ"

    @classmethod
    def _try_llm_enrichment(
        cls,
        score: int,
        total: int,
        score_10: float,
        weak_stats: List[Dict[str, Any]],
    ) -> Optional[Dict[str, Any]]:
        if os.environ.get("TESTING") == "1":
            return None

        provider = settings.LLM_PROVIDER.lower()
        if provider not in ("openai", "gemini"):
            return None
        if provider == "openai" and not settings.OPENAI_API_KEY:
            return None
        if provider == "gemini" and not settings.GEMINI_API_KEY:
            return None

        stats_json = json.dumps(weak_stats, ensure_ascii=False, indent=2)
        prompt = f"""Bạn là Cố vấn Học tập AI (Academic Study Advisor) của hệ thống SmartStudy AI.
Sinh viên vừa hoàn thành bài kiểm tra trắc nghiệm với kết quả: {score}/{total} câu đúng ({score_10}/10 điểm).

Dưới đây là thống kê định lượng các chủ đề sinh viên làm sai hoặc bỏ trống:
{stats_json}

Hãy trả về DUY NHẤT một JSON Object theo cấu trúc sau (tiếng Việt khích lệ, cụ thể, sát trang tài liệu):
{{
  "overall_summary": "Nhận xét tổng quan 2-3 câu về năng lực hiện tại và phần cần tập trung cải thiện...",
  "topic_tips": {{
    "Tên chủ đề": "Lời khuyên cụ thể cần chú ý khái niệm/phân biệt gì khi đọc lại các trang tài liệu đó..."
  }},
  "next_steps": [
    "Bước hành động 1...",
    "Bước hành động 2...",
    "Bước hành động 3..."
  ]
}}
"""
        try:
            raw_text = ""
            if provider == "openai":
                with httpx.Client(timeout=25.0) as client:
                    res = client.post(
                        "https://api.openai.com/v1/chat/completions",
                        headers={
                            "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                            "Content-Type": "application/json",
                        },
                        json={
                            "model": settings.OPENAI_MODEL or "gpt-4o-mini",
                            "temperature": 0.2,
                            "messages": [{"role": "user", "content": prompt}],
                        },
                    )
                    if res.status_code == 200:
                        raw_text = res.json()["choices"][0]["message"]["content"]
            elif provider == "gemini":
                gemini_model = settings.GEMINI_MODEL or "gemini-2.0-flash"
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{gemini_model}:generateContent?key={settings.GEMINI_API_KEY}"
                with httpx.Client(timeout=25.0) as client:
                    res = client.post(
                        url,
                        json={
                            "contents": [{"parts": [{"text": prompt}]}],
                            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 1024},
                        },
                    )
                    if res.status_code == 200:
                        cands = res.json().get("candidates", [])
                        if cands:
                            raw_text = cands[0].get("content", {}).get("parts", [{}])[0].get("text", "")

            if raw_text:
                cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text.strip(), flags=re.IGNORECASE)
                obj_match = re.search(r"\{[\s\S]*\}", cleaned)
                if obj_match:
                    return json.loads(obj_match.group(0))
        except Exception:
            return None
        return None

    @classmethod
    def generate_study_advice(
        cls,
        results: List[QuestionResultItem],
        difficulty: str = "mixed",
    ) -> StudyAdviceResponse:
        total = len(results)
        if total == 0:
            return StudyAdviceResponse(
                is_perfect_score=False,
                overall_summary="Chưa có dữ liệu câu trả lời để phân tích.",
                mastered_topics=[],
                weak_topics=[],
                next_steps=["Thực hiện bài kiểm tra trắc nghiệm để nhận lộ trình ôn tập cá nhân hóa."],
            )

        correct_items = [r for r in results if r.is_correct]
        missed_items = [r for r in results if not r.is_correct]
        score = len(correct_items)
        score_10 = round((score / total) * 10, 2)

        # Group all questions by topic
        topic_totals: Dict[str, int] = defaultdict(int)
        topic_missed: Dict[str, List[QuestionResultItem]] = defaultdict(list)

        for item in results:
            t_name = (item.topic or "Kiến thức trọng tâm bài giảng").strip()
            topic_totals[t_name] += 1
            if not item.is_correct:
                topic_missed[t_name].append(item)

        mastered_topics = [
            t for t, tot in topic_totals.items()
            if len(topic_missed.get(t, [])) == 0
        ]

        # CASE 1: 100% Perfect Score
        if len(missed_items) == 0:
            topics_preview = ", ".join(mastered_topics[:5]) if mastered_topics else "toàn bộ nội dung đã chọn"
            next_diff_suggestion = (
                "Thử sức với bộ đề 30 câu ở mức độ Khó (Hard) để rèn luyện kỹ năng phân tích tình huống."
                if difficulty != "hard"
                else "Tiếp tục mở rộng ôn tập sang các tài liệu bài giảng tiếp theo trong môn học."
            )
            return StudyAdviceResponse(
                is_perfect_score=True,
                overall_summary=(
                    f"Xuất sắc! Bạn đã trả lời chính xác tuyệt đối {score}/{total} câu hỏi ({score_10}/10 điểm) "
                    f"và nắm rất vững các mảng kiến thức: {topics_preview}."
                ),
                mastered_topics=mastered_topics,
                weak_topics=[],
                next_steps=[
                    next_diff_suggestion,
                    "Sử dụng Trợ lý RAG Chat để đặt các câu hỏi mở rộng hoặc so sánh chuyên sâu giữa các chương.",
                ],
            )

        # CASE 2: Has wrong or unanswered questions -> rank weak topics quantitatively
        ranked_topics = sorted(
            topic_missed.items(),
            key=lambda kv: (len(kv[1]), len(kv[1]) / max(1, topic_totals[kv[0]])),
            reverse=True,
        )

        weak_stats_for_llm: List[Dict[str, Any]] = []
        draft_weak_items: List[Dict[str, Any]] = []

        for topic_name, missed_list in ranked_topics:
            tot_in_topic = topic_totals[topic_name]
            wrong_cnt = len(missed_list)
            err_rate = wrong_cnt / max(1, tot_in_topic)

            priority = "Cao" if (wrong_cnt >= 2 or err_rate >= 0.6) else "Trung bình"

            # Group exact pages per source document
            doc_pages_map: Dict[str, set[int]] = defaultdict(set)
            doc_ids_map: Dict[str, Optional[int]] = {}
            sample_explanations: List[str] = []

            for m in missed_list:
                d_name = m.source_doc_name or m.source_document or "Tài liệu môn học"
                p_no = m.source_page_number or m.source_page or 1
                doc_pages_map[d_name].add(int(p_no))
                doc_ids_map[d_name] = m.source_document_id
                if m.explanation and len(sample_explanations) < 2:
                    sample_explanations.append(m.explanation)

            formatted_refs: List[str] = []
            pages_detail: List[Dict[str, Any]] = []
            for d_name, p_set in doc_pages_map.items():
                sorted_pages = sorted(p_set)
                pages_str = ", ".join(f"Trang {p}" for p in sorted_pages)
                formatted_refs.append(f"{d_name} — {pages_str}")
                pages_detail.append({
                    "document_id": doc_ids_map.get(d_name),
                    "doc_name": d_name,
                    "pages": sorted_pages,
                })

            unanswered_in_topic = sum(1 for m in missed_list if m.is_unanswered)
            if unanswered_in_topic == wrong_cnt:
                ratio_text = f"Bỏ trống {wrong_cnt}/{tot_in_topic} câu"
            elif unanswered_in_topic > 0:
                ratio_text = f"Sai/Bỏ trống {wrong_cnt}/{tot_in_topic} câu"
            else:
                ratio_text = f"Sai {wrong_cnt}/{tot_in_topic} câu"

            default_tip = (
                f"Đọc kỹ lại phần '{topic_name}' tại {'; '.join(formatted_refs)}, "
                f"đặc biệt lưu ý các khái niệm và mệnh đề cốt lõi dễ nhầm lẫn giữa các phương án."
            )
            suggested_prompt = (
                f"Hãy giải thích chi tiết và tóm tắt các ý trọng tâm dễ nhầm lẫn của chủ đề \"{topic_name}\" "
                f"dựa trên tài liệu {'; '.join(formatted_refs)}."
            )

            weak_stats_for_llm.append({
                "topic": topic_name,
                "error_ratio": ratio_text,
                "references": formatted_refs,
                "missed_points": sample_explanations,
            })
            draft_weak_items.append({
                "topic": topic_name,
                "priority": priority,
                "wrong_count": wrong_cnt,
                "total_count": tot_in_topic,
                "error_ratio_text": ratio_text,
                "documents_and_pages": formatted_refs,
                "pages_detail": pages_detail,
                "default_tip": default_tip,
                "suggested_prompt": suggested_prompt,
            })

        llm_enriched = cls._try_llm_enrichment(score, total, score_10, weak_stats_for_llm)
        llm_tips = (llm_enriched or {}).get("topic_tips") if isinstance(llm_enriched, dict) else {}

        weak_topic_objs: List[WeakTopicItem] = []
        for d in draft_weak_items:
            custom_tip = (
                llm_tips.get(d["topic"])
                if isinstance(llm_tips, dict) and llm_tips.get(d["topic"])
                else d["default_tip"]
            )
            weak_topic_objs.append(
                WeakTopicItem(
                    topic=d["topic"],
                    priority=d["priority"],
                    wrong_count=d["wrong_count"],
                    total_count=d["total_count"],
                    error_ratio_text=d["error_ratio_text"],
                    documents_and_pages=d["documents_and_pages"],
                    pages_detail=d["pages_detail"],
                    action_tip=str(custom_tip),
                    suggested_prompt=d["suggested_prompt"],
                )
            )

        grade = cls.compute_grade_label(score_10)
        top_weak_names = ", ".join(w.topic for w in weak_topic_objs[:3])
        default_summary = (
            f"Bạn đạt {score}/{total} câu đúng ({score_10}/10 điểm — Xếp loại: {grade}). "
            f"Để cải thiện điểm số nhanh nhất, bạn cần ưu tiên ôn tập lại {len(weak_topic_objs)} phần kiến thức đang hổng, "
            f"trọng tâm là: {top_weak_names}."
        )
        if mastered_topics:
            default_summary += f" Bạn đã nắm vững tốt phần: {', '.join(mastered_topics[:3])}."

        top_refs = weak_topic_objs[0].documents_and_pages[0] if weak_topic_objs and weak_topic_objs[0].documents_and_pages else "các trang tài liệu được đánh dấu"
        default_next_steps = [
            f"Bước 1: Mở lại {top_refs} và đọc kỹ các chủ đề mức ưu tiên Cao ở bảng dưới.",
            "Bước 2: Bấm nút \"Hỏi trợ lý AI về phần này\" ở từng chủ đề yếu để được giải thích cặn kẽ các khái niệm dễ nhầm lẫn.",
            "Bước 3: Sau khi ôn xong các trang chỉ định, tạo lại một đề kiểm tra 20 câu mới để kiểm chứng mức độ tiến bộ.",
        ]

        overall_summary = (
            str(llm_enriched.get("overall_summary")).strip()
            if isinstance(llm_enriched, dict) and llm_enriched.get("overall_summary")
            else default_summary
        )
        next_steps = (
            [str(s) for s in llm_enriched.get("next_steps") if str(s).strip()][:4]
            if isinstance(llm_enriched, dict) and isinstance(llm_enriched.get("next_steps"), list) and llm_enriched.get("next_steps")
            else default_next_steps
        )

        return StudyAdviceResponse(
            is_perfect_score=False,
            overall_summary=overall_summary,
            mastered_topics=mastered_topics,
            weak_topics=weak_topic_objs,
            next_steps=next_steps,
        )
