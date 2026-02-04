import streamlit as st
import anthropic
import json
import time
from typing import Dict, List
from datetime import datetime, timedelta

# ===========================
# 페이지 설정
# ===========================
st.set_page_config(
    page_title="AI 릴스 자동 제작 시스템",
    page_icon="🎬",
    layout="wide"
)

# ===========================
# CSS 스타일
# ===========================
st.markdown("""
<style>
    /* 전체 텍스트 크기 */
    .stMarkdown { font-size: 14px; line-height: 1.6; }
    
    /* 트렌드 카드 */
    .trend-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    .trend-header {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 12px;
        font-size: 16px;
        font-weight: 700;
    }
    .grade-badge {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }
    
    /* 점수 바 */
    .score-bar {
        background: #f1f5f9;
        border-radius: 8px;
        height: 10px;
        overflow: hidden;
        margin: 8px 0;
    }
    .score-fill {
        height: 100%;
        background: linear-gradient(90deg, #667eea, #764ba2);
        transition: width 0.3s ease;
    }
    
    /* 메시지 테이블 */
    .msg-table {
        width: 100%;
        border-collapse: collapse;
        margin: 12px 0;
        font-size: 13px;
    }
    .msg-table th {
        background: #f8fafc;
        padding: 10px 12px;
        text-align: left;
        font-weight: 600;
        color: #475569;
        border: 1px solid #e2e8f0;
    }
    .msg-table td {
        padding: 10px 12px;
        border: 1px solid #e2e8f0;
        vertical-align: top;
    }
    .msg-table tbody tr:hover {
        background: #f8fafc;
    }
    
    /* 페르소나 카드 */
    .persona-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 18px;
        margin-bottom: 14px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }
    .persona-header {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 14px;
    }
    .persona-avatar {
        width: 50px;
        height: 50px;
        border-radius: 50%;
        background: linear-gradient(135deg, #667eea, #764ba2);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
        flex-shrink: 0;
    }
    
    /* 행동 체크박스 */
    .action-check {
        display: inline-block;
        background: #eef2ff;
        color: #4f46e5;
        padding: 4px 10px;
        border-radius: 16px;
        font-size: 12px;
        margin: 4px 4px 4px 0;
    }
    
    /* 종합 인사이트 */
    .insight-block {
        background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
        color: white;
        border-radius: 16px;
        padding: 32px;
        margin: 24px 0;
    }
    .insight-block h3 {
        margin: 0 0 16px 0;
        font-size: 20px;
        font-weight: 700;
    }
    .insight-block p {
        margin: 8px 0;
        line-height: 1.7;
        opacity: 0.95;
    }
    
    /* Higgsfield 코드 */
    .hf-code {
        background: #1e1e2e;
        color: #cdd6f4;
        border-radius: 10px;
        padding: 18px 22px;
        font-family: 'Courier New', monospace;
        font-size: 13px;
        margin: 12px 0;
        border: 1px solid #313244;
        line-height: 1.6;
    }
    .hf-label { color: #a6e3a1; font-weight: 600; }
    .hf-value { color: #cba6f7; }
</style>
""", unsafe_allow_html=True)

# ===========================
# 세션 상태
# ===========================
if 'workflow_results' not in st.session_state:
    st.session_state.workflow_results = {}

# ===========================
# 타이틀
# ===========================
st.title("🎬 AI 릴스 자동 제작 시스템")
st.markdown("---")

# ===========================
# 사이드바
# ===========================
with st.sidebar:
    st.header("⚙️ API 설정")
    
    anthropic_key = st.text_input(
        "Anthropic API Key",
        type="password",
        help="Claude AI 사용 (필수)"
    )
    
    youtube_key = st.text_input(
        "YouTube Data API Key",
        type="password",
        help="트렌드 수집 (필수)"
    )
    
    st.markdown("---")
    
    st.subheader("📊 밈 점수 기준")
    with st.expander("점수 계산 방식"):
        st.markdown("""
        **100점 만점**
        
        - 🚀 바이럴 속도 (30점) — 시간당 조회수
        - 💬 참여도 (25점) — 좋아요+댓글 비율
        - 🔄 공유 가능성 (20점) — 댓글/좋아요 비율
        - 📋 모방 가능성 (15점) — 챌린지 키워드
        - 👶 Z세대 친화성 (10점) — 채널 규모
        
        **등급**
        - 🔥 80+ : 폭발적 밈
        - ⚡ 60+ : 강력한 밈
        - 📈 40+ : 잠재력 있음
        """)
    
    st.markdown("---")
    
    if youtube_key:
        st.success("✅ 트렌드 수집 준비 완료")
    else:
        st.warning("⚠️ YouTube API 키 필요")
    
    st.markdown("---")
    st.markdown("🔗 [Anthropic Console](https://console.anthropic.com)")
    st.markdown("🔗 [Google Cloud](https://console.cloud.google.com)")

# ===========================
# 메인 입력 폼
# ===========================
col1, col2 = st.columns(2)

with col1:
    st.subheader("📝 프로모션 정보")
    brand_name = st.text_input("브랜드명", value="ZEM", placeholder="예: 갤럭시, T우주")
    campaign_name = st.text_input("캠페인명", value="새학기 프로모션", placeholder="예: S25 출시")
    campaign_benefit = st.text_area(
        "주요 혜택",
        value="가입 시 경품 증정\n- 1등: 아이패드\n- 2등: 에어팟\n- 3등: 스타벅스 기프티콘",
        height=100
    )

with col2:
    st.subheader("🔍 트렌드 검색 조건")
    
    # 콘텐츠 카테고리
    content_categories = st.multiselect(
        "콘텐츠 카테고리",
        ["챌린지/댄스", "밈/유머", "트렌드/바이럴", "먹방/리뷰", 
         "일상/Vlog", "음악/퍼포먼스", "교육/정보", "뷰티/패션", "게임/e스포츠"],
        default=["챌린지/댄스", "밈/유머", "트렌드/바이럴"],
        help="여러 카테고리 선택 가능"
    )
    
    # 검색기간 + 최소밈점수
    col_a, col_b = st.columns(2)
    with col_a:
        search_days = st.selectbox(
            "검색 기간",
            [1, 3, 7, 14, 30],
            index=2,
            format_func=lambda x: f"최근 {x}일"
        )
    with col_b:
        min_meme_score = st.slider(
            "최소 밈 점수",
            min_value=0,
            max_value=100,
            value=60,
            step=10,
            help="이 점수 이상만 선택"
        )
    
    # 추가 필터: 최소 조회수
    min_views = st.selectbox(
        "최소 조회수",
        [0, 10000, 50000, 100000, 500000],
        index=1,
        format_func=lambda x: "제한 없음" if x == 0 else f"{x:,}회 이상",
        help="조회수 필터로 퀄리티 트렌드만 선택"
    )

st.markdown("---")

# ===========================
# 타겟 오디언스
# ===========================
st.subheader("🎯 타겟 오디언스 설정")

col1, col2 = st.columns(2)

with col1:
    st.markdown("##### 👥 연령 / 세대")
    age_segments = st.multiselect(
        "연령 세그먼트 선택",
        [
            "어린이 (5-12세)",
            "청소년 전기 (13-15세)",
            "청소년 후기 (16-19세)",
            "대학생/20대 초반 (20-24세)",
            "밀레니얼 초기 (25-29세)",
            "밀레니얼 후기 (30-34세)",
            "X세대 (35-49세)",
            "베이비붐 세대 (50-64세)",
            "시니어 (65세 이상)"
        ],
        default=["청소년 후기 (16-19세)", "대학생/20대 초반 (20-24세)"],
        help="여러 연령대 선택 가능"
    )

with col2:
    st.markdown("##### 💡 타겟 특성")
    target_traits = st.multiselect(
        "특성 선택",
        [
            "학생/학습자",
            "학부모",
            "직장인",
            "트렌드 얼리어답터",
            "가성비 추구형",
            "프리미엄 추구형",
            "테크 마니아",
            "라이프스타일 중시형",
            "자기계발 추구형",
            "실용/편의 중시형"
        ],
        default=["학생/학습자", "가성비 추구형"],
        help="여러 특성 선택 가능"
    )

st.markdown("---")


# ===========================
# 밈 점수 계산
# ===========================
class MemePotentialScorer:
    @staticmethod
    def calculate_score(video_data: Dict) -> Dict:
        speed = MemePotentialScorer._speed(video_data)
        engage = MemePotentialScorer._engagement(video_data)
        share = MemePotentialScorer._share(video_data)
        replic = MemePotentialScorer._replicability(video_data)
        genz = MemePotentialScorer._genz(video_data)
        raw = speed + engage + share + replic + genz
        tw = MemePotentialScorer._time_weight(video_data)
        total = round(min(raw * tw, 100), 1)

        if total >= 80:
            grade, emoji = "폭발적 밈", "🔥"
        elif total >= 60:
            grade, emoji = "강력한 밈", "⚡"
        elif total >= 40:
            grade, emoji = "잠재력 있음", "📈"
        else:
            grade, emoji = "일반 트렌드", "➡️"

        return {
            'total_score': total,
            'raw_score': round(raw, 1),
            'speed_score': speed,
            'engagement_score': engage,
            'share_score': share,
            'replicability_score': replic,
            'genz_score': genz,
            'time_weight': tw,
            'grade': grade,
            'grade_emoji': emoji
        }

    @staticmethod
    def _speed(v):
        try:
            pub = datetime.fromisoformat(v.get('published_at', '').replace('Z', '+00:00'))
            h = max((datetime.now(pub.tzinfo) - pub).total_seconds() / 3600, 1)
            vph = int(v.get('views', 0)) / h
            if vph >= 10000: return 30
            if vph >= 5000: return 25
            if vph >= 2000: return 20
            if vph >= 1000: return 15
            if vph >= 500: return 10
            return 5
        except:
            return 5

    @staticmethod
    def _engagement(v):
        try:
            views = int(v.get('views', 0))
            if views == 0: return 0
            rate = (int(v.get('likes', 0)) + int(v.get('comments', 0))) / views * 100
            if rate >= 5: return 25
            if rate >= 3: return 20
            if rate >= 2: return 15
            if rate >= 1: return 10
            if rate >= 0.5: return 5
            return 2
        except:
            return 2

    @staticmethod
    def _share(v):
        try:
            likes = int(v.get('likes', 0))
            if likes == 0: return 0
            r = int(v.get('comments', 0)) / likes
            if r >= 0.3: return 20
            if r >= 0.2: return 15
            if r >= 0.15: return 10
            if r >= 0.1: return 5
            return 2
        except:
            return 2

    @staticmethod
    def _replicability(v):
        t = (v.get('title', '') + ' ' + v.get('description', '')).lower()
        s = 0
        for kw in ['챌린지', 'challenge', '따라하기', 'try', '해보']:
            s += 5 if kw in t else 0
        for kw in ['쉬운', 'easy', 'simple', '간단']:
            s += 2 if kw in t else 0
        for kw in ['전문가', '프로', 'pro', '장비', '고가']:
            s -= 3 if kw in t else 0
        return max(0, min(s, 15))

    @staticmethod
    def _genz(v):
        try:
            sub = int(v.get('channel_subscribers', 0))
            if 100000 <= sub <= 5000000: return 10
            if 50000 <= sub < 100000: return 7
            if 10000 <= sub < 50000: return 5
            if sub > 5000000: return 5
            return 2
        except:
            return 2

    @staticmethod
    def _time_weight(v):
        try:
            pub = datetime.fromisoformat(v.get('published_at', '').replace('Z', '+00:00'))
            h = (datetime.now(pub.tzinfo) - pub).total_seconds() / 3600
            if h <= 24: return 1.5
            if h <= 72: return 1.2
            if h <= 168: return 1.0
            return 0.8
        except:
            return 1.0


# ===========================
# YouTube Shorts 수집
# ===========================
class YouTubeShortsCollector:
    CATEGORY_KEYWORDS = {
        "챌린지/댄스": ["챌린지", "댄스", "dance challenge"],
        "밈/유머": ["밈", "웃기는", "funny", "코미디"],
        "트렌드/바이럴": ["바이럴", "trending", "인기"],
        "먹방/리뷰": ["먹방", "food", "리뷰"],
        "일상/Vlog": ["일상", "vlog", "브이로그"],
        "음악/퍼포먼스": ["음악", "music", "퍼포먼스"],
        "교육/정보": ["교육", "정보", "tips"],
        "뷰티/패션": ["뷰티", "패션", "메이크업"],
        "게임/e스포츠": ["게임", "gaming", "e스포츠"]
    }

    def __init__(self, api_key: str):
        self.api_key = api_key

    def search_viral_shorts(self, categories: List[str], days: int, min_views: int, max_results: int = 30) -> List[Dict]:
        if not self.api_key:
            return []
        
        try:
            import requests

            # 카테고리별 키워드 수집
            keywords = []
            for cat in categories:
                keywords.extend(self.CATEGORY_KEYWORDS.get(cat, []))
            
            if not keywords:
                keywords = ["shorts", "바이럴"]

            # 검색 쿼리 생성
            query = " OR ".join(keywords[:5])  # API 제한 고려
            
            published_after = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")

            # Search API
            search_url = "https://www.googleapis.com/youtube/v3/search"
            search_params = {
                "part": "snippet",
                "q": query,
                "type": "video",
                "videoDuration": "short",
                "order": "viewCount",
                "maxResults": max_results,
                "publishedAfter": published_after,
                "regionCode": "KR",
                "relevanceLanguage": "ko",
                "key": self.api_key
            }

            resp = requests.get(search_url, params=search_params, timeout=10)
            data = resp.json()
            
            if "items" not in data or not data["items"]:
                return []

            video_ids = [item["id"]["videoId"] for item in data["items"]]

            # Videos API
            videos_resp = requests.get(
                "https://www.googleapis.com/youtube/v3/videos",
                params={
                    "part": "snippet,statistics,contentDetails",
                    "id": ",".join(video_ids),
                    "key": self.api_key
                },
                timeout=10
            )
            videos_data = videos_resp.json()
            
            if "items" not in videos_data:
                return []

            # Channels API
            ch_ids = list(set(item["snippet"]["channelId"] for item in videos_data["items"]))
            ch_resp = requests.get(
                "https://www.googleapis.com/youtube/v3/channels",
                params={
                    "part": "statistics",
                    "id": ",".join(ch_ids),
                    "key": self.api_key
                },
                timeout=10
            )
            ch_data = ch_resp.json()
            ch_subs = {c["id"]: c["statistics"].get("subscriberCount", "0") for c in ch_data.get("items", [])}

            # 데이터 정리
            shorts = []
            for item in videos_data["items"]:
                vid = item["id"]
                snip = item["snippet"]
                stat = item["statistics"]
                
                views = int(stat.get("viewCount", "0"))
                
                # 최소 조회수 필터
                if min_views > 0 and views < min_views:
                    continue
                
                info = {
                    "video_id": vid,
                    "title": snip["title"],
                    "channel": snip["channelTitle"],
                    "channel_id": snip["channelId"],
                    "channel_subscribers": ch_subs.get(snip["channelId"], "0"),
                    "published_at": snip["publishedAt"],
                    "thumbnail": snip["thumbnails"].get("high", {}).get("url", ""),
                    "description": snip.get("description", "")[:300],
                    "url": f"https://youtube.com/shorts/{vid}",
                    "views": str(views),
                    "likes": stat.get("likeCount", "0"),
                    "comments": stat.get("commentCount", "0"),
                }
                
                info["meme_score"] = MemePotentialScorer.calculate_score(info)
                shorts.append(info)

            # 밈 점수로 정렬
            shorts.sort(key=lambda x: x["meme_score"]["total_score"], reverse=True)
            return shorts

        except Exception as e:
            st.error(f"YouTube API 오류: {str(e)}")
            return []


# ===========================
# 페르소나 생성기
# ===========================
class PersonaGenerator:
    PERSONAS = {
        "어린이 (5-12세)": {
            "학생/학습자": {
                "name": "짜루", "age": 9, "emoji": "🧒",
                "tagline": "엄마 몰래 폰 보는 초4",
                "context": "학교 끝나고 숙제 하는 척하면서 유튜브 쇼츠 보는 거 진짜 재밌음.",
                "말투": "짧은 문장, 아이 감성"
            },
            "가성비 추구형": {
                "name": "하연", "age": 11, "emoji": "🎀",
                "tagline": "용돈 받으면 과자 사는 초6",
                "context": "용돈 생기면 과자 사는데, 이벤트 당첨되면 엄청 신남.",
                "말투": "신나는 말투"
            }
        },
        "청소년 전기 (13-15세)": {
            "학생/학습자": {
                "name": "민아", "age": 14, "emoji": "📖",
                "tagline": "중2라 공부랑 폰 사이에서 고민",
                "context": "중학교 들어오니 공부량이 늘었음. 근데 쉬는 시간마다 폰은 손에서 안 놓음.",
                "말투": "반말, ㅋㅋ 많음"
            },
            "가성비 추구형": {
                "name": "세준", "age": 15, "emoji": "💵",
                "tagline": "용돈 아끼면서 이벤트 사냥",
                "context": "용돈이 적어서 이벤트 정보 열심히 찾음. 친구들한테 꿀정보 공유.",
                "말투": "실용적, ㅇㅇ 많이 씀"
            }
        },
        "청소년 후기 (16-19세)": {
            "학생/학습자": {
                "name": "민지", "age": 17, "emoji": "🎓",
                "tagline": "내신 준비하느라 바쁜 고3",
                "context": "고3이라 공부는 해야 하는데 폰이 더 재밌음. 쉬는 시간마다 쇼츠로 스트레스 풀기.",
                "말투": "ㅋㅋㅋ 많이 씀, 줄임말"
            },
            "가성비 추구형": {
                "name": "지훈", "age": 18, "emoji": "💰",
                "tagline": "용돈으로 알뜰하게 사는 고딩",
                "context": "용돈 한정이라 할인/이벤트 정보에 민감. 친구들한테 공유하는 게 낙.",
                "말투": "~ㅋㅋ, 이모티콘"
            },
            "트렌드 얼리어답터": {
                "name": "수아", "age": 19, "emoji": "✨",
                "tagline": "학교 트렌드 선도자",
                "context": "새 밈 나오면 제일 먼저 따라하고 친구들한테 알려줌.",
                "말투": "완전, 대박 자주 씀"
            }
        },
        "대학생/20대 초반 (20-24세)": {
            "학생/학습자": {
                "name": "현우", "age": 21, "emoji": "📚",
                "tagline": "시험 기간엔 유튜브가 더 재밌는 대학생",
                "context": "전공 공부 해야 하는데 쇼츠 보다 보면 시간 순삭.",
                "말투": "~ㅋㅋ, 존댓말/반말 섞임"
            },
            "가성비 추구형": {
                "name": "준호", "age": 22, "emoji": "💸",
                "tagline": "알바로 번 돈 아껴쓰는 대학생",
                "context": "알바+학교 병행. 돈 없어서 할인/이벤트에 민감.",
                "말투": "~임, ~ㅇㅇ"
            },
            "직장인": {
                "name": "예진", "age": 24, "emoji": "💼",
                "tagline": "첫 직장 다니는 사회초년생",
                "context": "회사 다니면서 월급 쪼개서 씀. 점심시간에 쇼츠 봄.",
                "말투": "정제됨, 이모티콘 적당"
            }
        },
        "밀레니얼 초기 (25-29세)": {
            "직장인": {
                "name": "수현", "age": 27, "emoji": "💻",
                "tagline": "퇴근 후 폰으로 세상 구경",
                "context": "회사 다니면서 시간 없음. 출퇴근길 쇼츠로 트렌드 따라감.",
                "말투": "정제된 말투"
            },
            "자기계발 추구형": {
                "name": "태민", "age": 28, "emoji": "📈",
                "tagline": "퇴근 후 자기계발하는 직장인",
                "context": "사이드 프로젝트 함. 효율적인 거 좋아함.",
                "말투": "차분하고 논리적"
            }
        }
    }

    @classmethod
    def generate_personas(cls, age_segments: List[str], traits: List[str]) -> List[Dict]:
        personas = []
        
        for age in age_segments:
            if age not in cls.PERSONAS:
                continue
            
            available = cls.PERSONAS[age]
            matched = False
            
            for trait in traits:
                if trait in available:
                    p = available[trait].copy()
                    p['age_segment'] = age
                    p['trait'] = trait
                    personas.append(p)
                    matched = True
            
            # 매칭 안 되면 해당 연령의 첫 번째 trait 사용
            if not matched and available:
                first_trait = list(available.keys())[0]
                p = available[first_trait].copy()
                p['age_segment'] = age
                p['trait'] = first_trait
                personas.append(p)
        
        # 최소 3명 확보
        defaults = [
            {
                "name": "기본A", "age": 15, "emoji": "👤",
                "tagline": "일반 사용자", "context": "다양한 콘텐츠 소비",
                "말투": "자연스러운 말투",
                "age_segment": "청소년 전기 (13-15세)",
                "trait": "학생/학습자"
            },
            {
                "name": "기본B", "age": 22, "emoji": "👤",
                "tagline": "일반 사용자", "context": "다양한 콘텐츠 소비",
                "말투": "자연스러운 말투",
                "age_segment": "대학생/20대 초반 (20-24세)",
                "trait": "가성비 추구형"
            },
            {
                "name": "기본C", "age": 30, "emoji": "👤",
                "tagline": "일반 사용자", "context": "다양한 콘텐츠 소비",
                "말투": "자연스러운 말투",
                "age_segment": "밀레니얼 초기 (25-29세)",
                "trait": "직장인"
            }
        ]
        
        idx = 0
        while len(personas) < 3 and idx < len(defaults):
            if defaults[idx]['name'] not in [p['name'] for p in personas]:
                personas.append(defaults[idx])
            idx += 1
        
        return personas[:3]


# ===========================
# AI 워크플로우
# ===========================
class ReelsWorkflow:
    def __init__(self, anthropic_key: str, youtube_key: str):
        self.client = anthropic.Anthropic(api_key=anthropic_key)
        self.youtube = YouTubeShortsCollector(youtube_key)

    def _call_claude(self, prompt: str) -> str:
        try:
            resp = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=8000,
                messages=[{"role": "user", "content": prompt}]
            )
            return "".join(b.text for b in resp.content if hasattr(b, 'text'))
        except Exception as e:
            return f"❌ 오류: {str(e)}"

    def agent_1(self, categories: List[str], days: int, min_score: int, min_views: int) -> Dict:
        """Agent 1: 트렌드 수집"""
        all_shorts = self.youtube.search_viral_shorts(categories, days, min_views, max_results=30)
        
        if not all_shorts:
            return {
                "shorts": [],
                "analysis": "트렌드를 찾을 수 없습니다.",
                "status": "실패"
            }
        
        # 최소 점수 필터링
        filtered = [s for s in all_shorts if s["meme_score"]["total_score"] >= min_score]
        
        if not filtered:
            st.warning(f"⚠️ {min_score}점 이상 영상이 없어서 전체 상위 3개를 선정했습니다.")
            filtered = all_shorts
        
        top3 = filtered[:3]
        
        # Claude 분석
        summary = "\n\n".join([
            f"**트렌드 {i}**\n"
            f"제목: {s['title']}\n"
            f"조회수: {int(s['views']):,}회\n"
            f"좋아요: {int(s['likes']):,}개\n"
            f"댓글: {int(s['comments']):,}개\n"
            f"밈 점수: {s['meme_score']['total_score']}점\n"
            f"설명: {s['description'][:150]}"
            for i, s in enumerate(top3, 1)
        ])
        
        analysis = self._call_claude(f"""
다음 3개 한국 YouTube Shorts 트렌드를 분석하세요.

{summary}

각 트렌드(1/2/3)별로 다음 형식으로 답하세요:

[트렌드1 분석]
• 핵심 밈 요소: (한줄)
• 바이럴 이유: (한줄)
• 마케팅 활용: (한줄)

[트렌드2 분석]
• 핵심 밈 요소:
• 바이럴 이유:
• 마케팅 활용:

[트렌드3 분석]
• 핵심 밈 요소:
• 바이럴 이유:
• 마케팅 활용:

[종합 인사이트]
• 공통 패턴: (한줄)
• 가장 강력한 요소: (한줄)
• 추천 활용 방향: (한줄)
""")
        
        return {
            "shorts": top3,
            "analysis": analysis,
            "status": "완료"
        }

    def agent_2(self, trends: List[Dict], analysis: str, campaign: Dict) -> Dict:
        """Agent 2: 메시지 전략"""
        detail = "\n".join([
            f"트렌드{i}: '{t['title']}' | 밈점수 {t['meme_score']['total_score']}점"
            for i, t in enumerate(trends, 1)
        ])
        
        result = self._call_claude(f"""
마케팅 카피라이터입니다.

트렌드:
{detail}

분석:
{analysis}

프로모션:
- 브랜드: {campaign['brand']}
- 캠페인: {campaign['campaign']}
- 혜택: {campaign['benefit']}

각 트렌드(1/2/3)별로 다음 형식으로 메시지를 만드세요.
표 형식으로 깔끔하게:

트렌드1 | 핵심카피 | 서브카피 | CTA | 밈활용
트렌드2 | 핵심카피 | 서브카피 | CTA | 밈활용
트렌드3 | 핵심카피 | 서브카피 | CTA | 밈활용
""")
        
        return {"analysis": result, "status": "완료"}

    def agent_3(self, msg_analysis: str) -> Dict:
        """Agent 3: 영상 기획"""
        result = self._call_claude(f"""
숏폼 크리에이티브 디렉터입니다.

메시지 전략:
{msg_analysis}

A/B/C 3가지 기획안을 만드세요. 각 기획안은:

[A안]
제목:
오프닝(0-3초):
전개(3-10초):
클로징(10-15초):
사운드:
차별점:

[B안]
제목:
오프닝(0-3초):
전개(3-10초):
클로징(10-15초):
사운드:
차별점:

[C안]
제목:
오프닝(0-3초):
전개(3-10초):
클로징(10-15초):
사운드:
차별점:
""")
        
        return {"analysis": result, "status": "완료"}

    def agent_4(self, concepts: Dict, personas: List[Dict]) -> Dict:
        """Agent 4: 고객 반응 (3명)"""
        feedbacks = []
        
        for persona in personas:
            result = self._call_claude(f"""
당신은 {persona['name']} ({persona['age']}세) 페르소나로 완전 빙의하세요.

특성: {persona['trait']}
일상: {persona['context']}
말투: {persona['말투']}

기획안:
{concepts['analysis']}

다음 형식으로 짧고 솔직하게:

첫인상: (한 문장)
좋은점: (1-2문장)
별로인점: (1-2문장)
행동: 끝까지보기, 저장, 공유, 액션 중 체크 (체크된 것만 나열)
한마디: (한 문장)
""")
            
            feedbacks.append({
                "persona": persona,
                "feedback": result
            })
        
        return {"feedbacks": feedbacks, "status": "완료"}

    def agent_5(self, feedback: Dict, concepts: Dict) -> Dict:
        """Agent 5: Higgsfield 제작 가이드"""
        fb_text = "\n".join([f['feedback'] for f in feedback.get('feedbacks', [])])
        
        result = self._call_claude(f"""
Higgsfield AI 영상 제작 전문가입니다.

기획안:
{concepts['analysis']}

고객 피드백:
{fb_text}

Higgsfield AI 상세 제작 가이드를 만드세요.

Scene별로:

[Scene 1 (0-3초)]
Prompt: (영어로 상세)
Motion Control: High/Medium/Low 중 선택 + 이유
Style: Realistic/Animated/Cinematic 중 선택 + 이유
Duration: 3s
Camera: Static/Zoom/Pan 중 선택 + 이유
CapCut 편집: 텍스트/효과

[Scene 2 (3-10초)]
Prompt:
Motion Control: + 이유
Style: + 이유
Duration: 7s
Camera: + 이유
CapCut 편집:

[Scene 3 (10-15초)]
Prompt:
Motion Control: + 이유
Style: + 이유
Duration: 5s
Camera: + 이유
CapCut 편집:

[최종 체크리스트]
□ BGM 추천
□ 텍스트 폰트/크기
□ 전환 효과
□ 렌더링 설정
""")
        
        return {"guide": result, "status": "완료"}


# ===========================
# 축하 이모지 (풍선 대신)
# ===========================
def show_cute_celebration():
    """강아지, 하트, 풍선 이모지가 조금씩 올라가는 효과"""
    emojis = ["🐶", "❤️", "🎈"] * 4
    positions = [10, 20, 30, 40, 50, 60, 70, 80, 90, 15, 35, 55]
    
    html = "<div>"
    for i, (emoji, pos) in enumerate(zip(emojis, positions)):
        delay = i * 0.15
        html += f"""
        <span style="
            position: fixed;
            bottom: 40px;
            left: {pos}%;
            font-size: 20px;
            animation: floatUp 2s ease-out {delay}s forwards;
            z-index: 9999;
        ">{emoji}</span>
        """
    html += "</div>"
    
    html += """
    <style>
    @keyframes floatUp {
        0% { transform: translateY(0); opacity: 1; }
        100% { transform: translateY(-150px); opacity: 0; }
    }
    </style>
    """
    
    st.markdown(html, unsafe_allow_html=True)


# ===========================
# 워크플로우 실행
# ===========================
if st.button("🚀 AI 워크플로우 시작하기", type="primary", use_container_width=True):
    # 검증
    if not anthropic_key:
        st.error("⚠️ Anthropic API 키를 입력하세요!")
        st.stop()
    
    if not youtube_key:
        st.error("⚠️ YouTube API 키를 입력하세요!")
        st.stop()
    
    if not age_segments or not target_traits:
        st.error("⚠️ 타겟 오디언스를 선택하세요!")
        st.stop()
    
    if not content_categories:
        st.error("⚠️ 콘텐츠 카테고리를 선택하세요!")
        st.stop()
    
    campaign_info = {
        "brand": brand_name,
        "campaign": campaign_name,
        "benefit": campaign_benefit
    }
    
    personas = PersonaGenerator.generate_personas(age_segments, target_traits)
    workflow = ReelsWorkflow(anthropic_key, youtube_key)
    
    progress = st.progress(0)
    status = st.empty()
    
    # Agent 1
    status.text("🔍 Agent 1: 트렌드 수집 중...")
    with st.spinner("한국 YouTube Shorts 바이럴 영상 수집 & 밈 점수 계산 중..."):
        trends_result = workflow.agent_1(content_categories, search_days, min_meme_score, min_views)
        st.session_state.workflow_results['trends'] = trends_result
    
    if trends_result['status'] == '실패':
        st.error(f"트렌드 수집 실패: {trends_result['analysis']}")
        st.stop()
    
    progress.progress(20)
    
    # Agent 2
    status.text("💬 Agent 2: 메시지 전략 수립 중...")
    with st.spinner("트렌드 기반 마케팅 메시지 생성 중..."):
        msg_result = workflow.agent_2(
            trends_result['shorts'],
            trends_result['analysis'],
            campaign_info
        )
        st.session_state.workflow_results['messages'] = msg_result
    
    progress.progress(40)
    
    # Agent 3
    status.text("🎨 Agent 3: 영상 기획안 작성 중...")
    with st.spinner("크리에이티브 릴스 기획안 생성 중..."):
        concept_result = workflow.agent_3(msg_result['analysis'])
        st.session_state.workflow_results['concepts'] = concept_result
    
    progress.progress(60)
    
    # Agent 4
    status.text("👥 Agent 4: 고객 반응 평가 중...")
    with st.spinner(f"{len(personas)}명의 페르소나가 기획안을 평가 중..."):
        feedback_result = workflow.agent_4(concept_result, personas)
        st.session_state.workflow_results['feedback'] = feedback_result
    
    progress.progress(80)
    
    # Agent 5
    status.text("🎬 Agent 5: Higgsfield 제작 가이드 생성 중...")
    with st.spinner("상세 제작 가이드 작성 중..."):
        prod_result = workflow.agent_5(feedback_result, concept_result)
        st.session_state.workflow_results['production'] = prod_result
    
    progress.progress(100)
    
    status.text("✅ 완료!")
    st.success("🎉 AI 워크플로우가 성공적으로 완료되었습니다!")
    time.sleep(0.5)
    show_cute_celebration()


# ===========================
# 결과 표시
# ===========================
if st.session_state.workflow_results:
    st.markdown("---")
    st.markdown("### 📊 워크플로우 결과")
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🔍 트렌드",
        "💬 메시지",
        "🎨 기획안",
        "👥 고객 반응",
        "🎬 제작 가이드"
    ])
    
    # ───────────────────────────
    # TAB 1: 트렌드
    # ───────────────────────────
    with tab1:
        trends = st.session_state.workflow_results.get('trends', {})
        shorts = trends.get('shorts', [])
        analysis = trends.get('analysis', '')
        
        if shorts:
            # 밈 트렌드 1/2/3 모두 펼쳐진 상태로 표시
            for i, short in enumerate(shorts, 1):
                sc = short['meme_score']
                views = int(short['views'])
                likes = int(short['likes'])
                comments = int(short['comments'])
                subs = int(short['channel_subscribers'])
                
                # 점수 바 계산
                bar_pct = min(sc['total_score'], 100)
                
                st.markdown(f"""
                <div class="trend-card">
                    <div class="trend-header">
                        <span style="font-size:24px;">{sc['grade_emoji']}</span>
                        <span>밈 트렌드 {i}</span>
                        <span class="grade-badge">{sc['total_score']}점 · {sc['grade']}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                col_thumb, col_info = st.columns([1, 2])
                
                with col_thumb:
                    if short['thumbnail']:
                        st.image(short['thumbnail'], use_container_width=True)
                    st.markdown(f"[▶️ 쇼츠 보기]({short['url']})")
                
                with col_info:
                    st.markdown(f"**{short['title']}**")
                    st.caption(f"📺 {short['channel']} · 구독자 {subs:,}명")
                    
                    # 통계
                    c1, c2, c3 = st.columns(3)
                    c1.metric("👁️ 조회수", f"{views:,}")
                    c2.metric("👍 좋아요", f"{likes:,}")
                    c3.metric("💬 댓글", f"{comments:,}")
                    
                    # 점수 바
                    st.markdown(f"""
                    <div style="margin-top:12px;">
                        <div style="display:flex; justify-content:space-between; font-size:12px; color:#64748b; margin-bottom:4px;">
                            <span>밈 점수</span>
                            <span>{sc['total_score']}/100</span>
                        </div>
                        <div class="score-bar">
                            <div class="score-fill" style="width:{bar_pct}%"></div>
                        </div>
                        <div style="display:flex; gap:12px; margin-top:6px; font-size:12px; color:#64748b;">
                            <span>🚀 속도 {sc['speed_score']}/30</span>
                            <span>💬 참여 {sc['engagement_score']}/25</span>
                            <span>🔄 공유 {sc['share_score']}/20</span>
                            <span>📋 모방 {sc['replicability_score']}/15</span>
                            <span>👶 Z세대 {sc['genz_score']}/10</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                # 트렌드 분석 (각 트렌드 바로 아래)
                if f"트렌드{i} 분석" in analysis or f"[트렌드{i}" in analysis:
                    st.markdown(f"##### 📝 트렌드 {i} 분석")
                    # 해당 트렌드 부분만 추출
                    lines = analysis.split('\n')
                    in_section = False
                    section_lines = []
                    
                    for line in lines:
                        if f"트렌드{i}" in line and "[" in line:
                            in_section = True
                        elif in_section:
                            if f"[트렌드{i+1}" in line or "[종합" in line:
                                break
                            section_lines.append(line)
                    
                    if section_lines:
                        st.markdown("\n".join(section_lines))
                    else:
                        st.caption("분석 내용을 파싱할 수 없습니다.")
                
                st.markdown("---")
            
            # 종합 인사이트
            if "[종합 인사이트]" in analysis:
                insight_lines = []
                in_insight = False
                
                for line in analysis.split('\n'):
                    if "[종합 인사이트]" in line:
                        in_insight = True
                    elif in_insight:
                        insight_lines.append(line)
                
                insight_text = "\n".join(insight_lines).strip()
                
                st.markdown(f"""
                <div class="insight-block">
                    <h3>💡 종합 인사이트</h3>
                    <p>{insight_text.replace(chr(10), '<br>')}</p>
                </div>
                """, unsafe_allow_html=True)
            
            st.download_button(
                "📥 트렌드 분석 다운로드",
                analysis,
                file_name="01_trends.txt"
            )
    
    # ───────────────────────────
    # TAB 2: 메시지
    # ───────────────────────────
    with tab2:
        messages = st.session_state.workflow_results.get('messages', {})
        analysis = messages.get('analysis', '')
        
        if analysis:
            st.markdown("#### 💬 마케팅 메시지 전략")
            
            # 표 형식 파싱
            lines = [l.strip() for l in analysis.split('\n') if l.strip()]
            
            # 표 형식인지 확인
            if '|' in analysis:
                st.markdown(analysis)
            else:
                # 일반 텍스트 형식
                st.markdown(analysis)
            
            st.download_button(
                "📥 메시지 전략 다운로드",
                analysis,
                file_name="02_messages.txt"
            )
    
    # ───────────────────────────
    # TAB 3: 기획안
    # ───────────────────────────
    with tab3:
        concepts = st.session_state.workflow_results.get('concepts', {})
        analysis = concepts.get('analysis', '')
        
        if analysis:
            st.markdown("#### 🎨 영상 기획안")
            
            # A/B/C안 파싱
            plans = {}
            current = None
            
            for line in analysis.split('\n'):
                if '[A안]' in line:
                    current = 'A안'
                    plans[current] = []
                elif '[B안]' in line:
                    current = 'B안'
                    plans[current] = []
                elif '[C안]' in line:
                    current = 'C안'
                    plans[current] = []
                elif current:
                    plans[current].append(line)
            
            if plans:
                tabs = st.tabs([f"📱 {k}" for k in plans.keys()])
                
                for tab, (name, lines) in zip(tabs, plans.items()):
                    with tab:
                        content = "\n".join(lines)
                        st.markdown(content)
            else:
                st.markdown(analysis)
            
            st.download_button(
                "📥 기획안 다운로드",
                analysis,
                file_name="03_concepts.txt"
            )
    
    # ───────────────────────────
    # TAB 4: 고객 반응 (3명)
    # ───────────────────────────
    with tab4:
        feedback = st.session_state.workflow_results.get('feedback', {})
        feedbacks = feedback.get('feedbacks', [])
        
        if feedbacks:
            st.markdown("#### 👥 실제 고객 반응")
            st.caption(f"선택한 타겟 오디언스 기반 페르소나 {len(feedbacks)}명 인터뷰")
            
            cols = st.columns(min(len(feedbacks), 3))
            
            for col, item in zip(cols, feedbacks):
                persona = item['persona']
                fb = item['feedback']
                
                with col:
                    # 페르소나 카드
                    st.markdown(f"""
                    <div class="persona-card">
                        <div class="persona-header">
                            <div class="persona-avatar">{persona['emoji']}</div>
                            <div>
                                <strong>{persona['name']}</strong><br>
                                <span style="font-size:12px; color:#64748b;">
                                    {persona['age']}세 · {persona['trait']}
                                </span>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # 피드백 파싱
                    fields = {}
                    for line in fb.split('\n'):
                        if ':' in line:
                            k, v = line.split(':', 1)
                            fields[k.strip()] = v.strip()
                    
                    # 첫인상
                    if '첫인상' in fields:
                        st.markdown(f"""
                        <div style="background:#eef2ff; padding:10px; border-radius:8px; margin-bottom:8px; border-left:3px solid #667eea;">
                            💬 <strong>첫인상</strong><br>
                            {fields['첫인상']}
                        </div>
                        """, unsafe_allow_html=True)
                    
                    # 좋은점
                    if '좋은점' in fields:
                        st.markdown(f"""
                        <div style="background:#f0fdf4; padding:10px; border-radius:8px; margin-bottom:8px;">
                            ❤️ <strong>좋은점</strong><br>
                            {fields['좋은점']}
                        </div>
                        """, unsafe_allow_html=True)
                    
                    # 별로인점
                    if '별로인점' in fields:
                        st.markdown(f"""
                        <div style="background:#fef2f2; padding:10px; border-radius:8px; margin-bottom:8px;">
                            😕 <strong>별로인점</strong><br>
                            {fields['별로인점']}
                        </div>
                        """, unsafe_allow_html=True)
                    
                    # 행동 (체크된 것만)
                    if '행동' in fields:
                        actions = [a.strip() for a in fields['행동'].split(',')]
                        badges = "".join([f'<span class="action-check">✅ {a}</span>' for a in actions if a])
                        st.markdown(f"""
                        <div style="margin:8px 0;">
                            <span style="font-size:12px; color:#64748b;">📱 행동</span><br>
                            {badges}
                        </div>
                        """, unsafe_allow_html=True)
                    
                    # 한마디
                    if '한마디' in fields:
                        st.markdown(f"""
                        <div style="background:linear-gradient(135deg,#667eea,#764ba2); color:white; padding:10px; border-radius:8px; text-align:center; font-weight:600;">
                            ⭐ {fields['한마디']}
                        </div>
                        """, unsafe_allow_html=True)
            
            # 다운로드
            all_fb = '\n\n'.join([
                f"=== {i['persona']['name']} ===\n{i['feedback']}"
                for i in feedbacks
            ])
            
            st.download_button(
                "📥 고객 반응 다운로드",
                all_fb,
                file_name="04_feedback.txt"
            )
    
    # ───────────────────────────
    # TAB 5: 제작 가이드
    # ───────────────────────────
    with tab5:
        production = st.session_state.workflow_results.get('production', {})
        guide = production.get('guide', '')
        
        if guide:
            st.markdown("#### 🎬 Higgsfield AI 제작 가이드")
            
            # Scene별 파싱
            scenes = {}
            current = None
            
            for line in guide.split('\n'):
                if line.startswith('[Scene'):
                    current = line.strip('[]')
                    scenes[current] = []
                elif line.startswith('[최종'):
                    current = line.strip('[]')
                    scenes[current] = []
                elif current:
                    scenes[current].append(line)
            
            if scenes:
                for name, lines in scenes.items():
                    st.markdown(f"##### 🎬 {name}")
                    
                    content = "\n".join(lines)
                    
                    # Prompt 부분 코드블록으로
                    if 'Prompt:' in content:
                        for line in lines:
                            if 'Prompt:' in line:
                                prompt_text = line.split('Prompt:', 1)[1].strip()
                                st.markdown(f"""
                                <div class="hf-code">
                                    <span class="hf-label">Higgsfield Prompt:</span><br>
                                    <span class="hf-value">{prompt_text}</span>
                                </div>
                                """, unsafe_allow_html=True)
                            else:
                                st.markdown(line)
                    else:
                        st.markdown(content)
                    
                    st.markdown("")
            else:
                st.markdown(guide)
            
            # 복사용
            st.markdown("---")
            st.markdown("##### 📋 Higgsfield 프롬프트 복사용")
            st.code(guide, language="text")
            st.caption("👆 우측 상단 복사 버튼 → Higgsfield.ai 붙여넣기")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.download_button(
                    "📥 제작 가이드 다운로드",
                    guide,
                    file_name="05_production_guide.txt",
                    use_container_width=True
                )
            
            with col2:
                st.download_button(
                    "📋 프롬프트만 다운로드",
                    guide,
                    file_name="higgsfield_prompts.txt",
                    type="primary",
                    use_container_width=True
                )

# ───────────────────────────
# 푸터
# ───────────────────────────
st.markdown("---")
st.markdown("""
<div style='text-align:center; color:#94a3b8; font-size:13px; padding:10px 0;'>
    🇰🇷 한국 트렌드 기반 AI 릴스 자동 제작 시스템<br>
    Streamlit · Claude AI · YouTube Data API
</div>
""", unsafe_allow_html=True)
