import streamlit as st
import random
import re
from datetime import datetime

st.set_page_config(
    page_title="리뷰 답글 생성기",
    page_icon="💬",
    layout="centered"
)

st.title("💬 리뷰 답글 생성기")
st.caption("배민 · 요기요 · 쿠팡이츠 리뷰에 자연스러운 답글을 만들어드립니다")

# 사이드바
with st.sidebar:
    st.header("가게 설정")
    business_name = st.text_input("가게 이름", placeholder="예: 맛있는치킨")
    owner_title = st.selectbox("호칭", ["사장님", "대표님"])
    
    st.divider()
    st.subheader("답글 스타일")
    length = st.radio("길이", ["짧게", "보통", "길게"], index=1, horizontal=True)
    include_menu = st.checkbox("주문 메뉴 언급하기", value=True)

# 메인
st.subheader("리뷰 붙여넣기")
review = st.text_area(
    "리뷰 내용",
    placeholder="배민에서 복사한 리뷰를 여기에 붙여넣으세요.\n\n여러 개일 경우 리뷰 사이에 --- 를 넣어주세요.",
    height=200,
    label_visibility="collapsed"
)

col1, col2 = st.columns(2)
with col1:
    generate = st.button("답글 생성", type="primary", use_container_width=True)
with col2:
    if st.button("초기화", use_container_width=True):
        st.rerun()

# ===== 생성 로직 =====
def extract_menu(text):
    menus = re.findall(r"[가-힣]{2,10}(?:치킨|피자|버거|김치|찌개|국|밥|면|튀김|만두|떡볶이|김밥|커피|라떼|에이드)", text)
    return menus[:2]

def analyze(text):
    neg = any(w in text for w in ["별로", "실망", "불친절", "늦", "아쉽", "최악", "다시는", "환불"])
    pos = any(w in text for w in ["맛있", "좋아", "최고", "친절", "추천", "또", "만족", "훌륭"])
    if neg and not pos:
        return "negative"
    if pos:
        return "positive"
    return "neutral"

def make_reply(review_text, biz, title, length, mention_menu):
    if not review_text.strip():
        return ""
    
    sentiment = analyze(review_text)
    menus = extract_menu(review_text) if mention_menu else []
    menu_mention = f" {', '.join(menus)} " if menus else ""
    
    greetings = [
        f"안녕하세요, {biz}입니다.",
        f"{biz} {title}입니다.",
        f"안녕하세요. {biz}에 주문해주셔서 감사합니다.",
    ]
    
    if sentiment == "positive":
        bodies = {
            "짧게": [
                f"소중한 리뷰 감사합니다.{menu_mention}맛있게 드셨다니 기쁩니다. 다음에도 찾아주세요!",
                f"따뜻한 후기 감사드립니다.{menu_mention}만족하셨다니 다행입니다.",
            ],
            "보통": [
                f"소중한 리뷰 정말 감사합니다.{menu_mention}맛있게 드셨다는 말씀에 저희도 너무 기쁩니다. 앞으로도 변함없이 정성껏 준비하겠습니다. 다음에 또 주문해주세요!",
                f"따뜻한 후기 남겨주셔서 감사합니다.{menu_mention}고객님께서 만족하셨다니 저희에게 큰 힘이 됩니다. 더 맛있는 음식으로 보답하겠습니다.",
            ],
            "길게": [
                f"소중한 리뷰 진심으로 감사드립니다.{menu_mention}맛있게 드셨다는 소식에 저희 직원들 모두 기뻐했습니다. 고객님의 만족이 저희의 가장 큰 보람입니다. 앞으로도 한결같은 정성으로 준비하겠습니다. 다음 주문도 기대하겠습니다!",
            ]
        }
    elif sentiment == "negative":
        bodies = {
            "짧게": [
                f"불편을 드려 죄송합니다.{menu_mention}개선하여 다시 찾아뵙겠습니다.",
                f"기대에 미치지 못해 사과드립니다. 지적해주신 부분 반영하겠습니다.",
            ],
            "보통": [
                f"먼저 불편을 드려 진심으로 사과드립니다.{menu_mention}고객님의 소중한 의견을 무겁게 받아들이고 즉시 개선하겠습니다. 다시 한번 기회를 주신다면 더 나은 모습으로 보답하겠습니다.",
                f"실망을 드려 죄송합니다.{menu_mention}지적해주신 내용을 바탕으로 빠르게 개선하도록 하겠습니다. 다음 주문 시에는 만족하실 수 있도록 노력하겠습니다.",
            ],
            "길게": [
                f"먼저 불편과 실망을 드려 진심으로 사과드립니다.{menu_mention}고객님께서 남겨주신 의견을 가슴 깊이 새기고, 같은 일이 반복되지 않도록 철저히 개선하겠습니다. 다시 찾아주시면 달라진 모습으로 보답드리겠습니다.",
            ]
        }
    else:
        bodies = {
            "짧게": ["리뷰 감사합니다. 더 나은 서비스로 보답하겠습니다."],
            "보통": ["소중한 리뷰 감사합니다. 고객님의 의견을 참고하여 계속해서 개선해나가겠습니다."],
            "길게": ["리뷰 남겨주셔서 감사합니다. 고객님의 소중한 피드백을 바탕으로 더 맛있는 음식과 서비스로 보답하겠습니다."],
        }
    
    closings = [
        f"감사합니다.\n{biz} 드림",
        f"좋은 하루 되세요!\n{biz}",
        f"다시 한번 감사드립니다.\n{biz}",
    ]
    
    greeting = random.choice(greetings)
    body = random.choice(bodies[length])
    closing = random.choice(closings)
    
    return f"{greeting}\n\n{body}\n\n{closing}"

# 결과 출력
if generate and review and business_name:
    reviews = [r.strip() for r in review.split("---") if r.strip()]
    
    st.divider()
    st.subheader("생성된 답글")
    
    for i, rev in enumerate(reviews, 1):
        reply = make_reply(rev, business_name, owner_title, length, include_menu)
        
        with st.container(border=True):
            if len(reviews) > 1:
                st.markdown(f"**리뷰 {i}**")
                st.caption(rev[:80] + "..." if len(rev) > 80 else rev)
            
            st.text_area(
                f"답글 {i}",
                value=reply,
                height=180,
                key=f"reply_{i}",
                label_visibility="collapsed"
            )
            st.caption("위 답글을 복사해서 배민에 붙여넣으세요")
    
    st.success(f"{len(reviews)}개 답글 생성 완료")

elif generate:
    if not business_name:
        st.warning("가게 이름을 입력해주세요.")
    if not review:
        st.warning("리뷰를 붙여넣어주세요.")

st.divider()
st.caption("리뷰 복사 → 붙여넣기 → 답글 생성 → 배민에 붙여넣기")
