import streamlit as st
from openai import OpenAI
import PyPDF2
import io

client = OpenAI()

st.title("SSAI Exam Copilot 📚")
st.write("강의자료를 올리면 요약 + 예상문제 + 학습 플랜을 생성해주는 서비스입니다.")

# 입력 영역
subject = st.text_input("과목 / 단원명", "인공지능 개론 1~5강")
exam_date = st.date_input("시험 날짜 선택")
uploaded_file = st.file_uploader("강의자료 업로드 (PDF 또는 TXT)", type=["pdf", "txt"])

difficulty = st.selectbox("문제 난이도", ["쉬움", "보통", "어려움"])

def extract_text(file):
    if file.name.endswith(".txt"):
        return file.read().decode("utf-8", errors="ignore")
    elif file.name.endswith(".pdf"):
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text
    else:
        return ""

def call_gpt(prompt):
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": "너는 대학 강의를 잘 이해하고 문제를 잘 만드는 조교야."},
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content

if st.button("요약 & 문제 & 학습 플랜 생성하기"):
    if not uploaded_file:
        st.warning("먼저 파일을 업로드 해 주세요.")
    else:
        with st.spinner("AI가 내용을 분석하는 중입니다..."):
            text = extract_text(uploaded_file)

            # 1) 요약
            summary_prompt = f"""
            아래는 '{subject}' 강의 자료의 내용이다. 대학생이 시험 공부용으로 보기 좋게
            핵심 개념 위주로 10줄 이내로 요약해줘.

            내용:
            {text[:8000]}
            """
            summary = call_gpt(summary_prompt)

            # 2) 예상 문제 생성
            question_prompt = f"""
            너는 '{subject}' 과목의 조교야.
            아래 요약과 내용을 보고 시험에 나올 만한 문제를 만들어줘.

            조건:
            - O/X 문제 5개
            - 객관식 5개 (보기 4개, 정답 1개 표시)
            - 단답형 5개
            - 난이도: {difficulty}
            - 각 문제 뒤에 정답과 간단한 해설도 한국어로 포함

            내용:
            {text[:8000]}
            """
            questions = call_gpt(question_prompt)

            # 3) 학습 플랜
            plan_prompt = f"""
            오늘부터 {exam_date}까지 '{subject}' 시험을 준비하려고 한다.
            위의 내용을 기준으로 효율적인 학습 계획을 세워줘.

            조건:
            - D-day 기준으로 오늘부터 시험 전날까지
            - 하루 단위로 해야 할 일을 bullet point로
            - 요약 읽기 / OX 풀기 / 객관식 풀기 / 오답 복습 등 포함
            """
            plan = call_gpt(plan_prompt)

        st.subheader("1. 핵심 요약")
        st.write(summary)

        st.subheader("2. 예상 문제 & 정답/해설")
        st.write(questions)

        st.subheader("3. 시험까지 학습 플랜")
        st.write(plan)

