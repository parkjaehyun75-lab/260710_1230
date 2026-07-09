# -*- coding: utf-8 -*-
"""
QUANT TERMINAL PRO — Single-file launcher/app
실행 방법:
  1) 더블클릭 또는: python quant_terminal_pro_single.py
  2) 필요한 패키지가 없으면 자동 설치 후 Streamlit으로 재실행합니다.
"""

# ──────────────────────────────────────────────────────────────
# SINGLE FILE BOOTSTRAP
# ──────────────────────────────────────────────────────────────
import os as _os
import sys as _sys
import subprocess as _subprocess
import importlib.util as _importlib_util


def _qt_has_module(module_name: str) -> bool:
    try:
        return _importlib_util.find_spec(module_name) is not None
    except Exception:
        return False


def _qt_pip_install(packages):
    if not packages:
        return True
    print("[QUANT TERMINAL] Installing missing packages:", ", ".join(packages))
    cmd = [_sys.executable, "-m", "pip", "install", "--upgrade"] + list(packages)
    try:
        return _subprocess.call(cmd) == 0
    except Exception as e:
        print("[QUANT TERMINAL] pip install failed:", e)
        return False


def _qt_bootstrap():
    """앱 구동에 필요한 모든 필수 라이브러리를 전수 검사하고, 미설치 시 100% 자동 설치를 완료한 후 실행합니다."""
    if _os.environ.get("QT_NO_BOOTSTRAP") == "1":
        return

    print("[QUANT TERMINAL] ===================================================")
    print("[QUANT TERMINAL] 🚀 인공지능 단말기 구동을 위한 라이브러리 검사 엔진 시작...")
    print("[QUANT TERMINAL] ===================================================")

    # 1. upgrade pip first to prevent older pip installation issues on Windows/Mac
    try:
        _subprocess.call([_sys.executable, "-m", "pip", "install", "--upgrade", "pip"], stdout=_subprocess.DEVNULL, stderr=_subprocess.DEVNULL)
    except Exception:
        pass

    required = [
        ("streamlit", "streamlit"),
        ("numpy", "numpy"),
        ("pandas", "pandas"),
        ("plotly", "plotly"),
        ("yfinance", "yfinance"),
        ("requests", "requests"),
        ("lxml", "lxml"),
        ("html5lib", "html5lib"),
        ("bs4", "beautifulsoup4"),
        ("reportlab", "reportlab"),
        ("qrcode", "qrcode"),
        ("pandas_market_calendars", "pandas-market-calendars"),
        ("kaleido", "kaleido"),
        ("FinanceDataReader", "finance-datareader"),
    ]

    missing = []
    for mod, pkg in required:
        if not _qt_has_module(mod):
            missing.append(pkg)
            print(f"[QUANT TERMINAL] ❌ 미설치 감지: {pkg} (설치 대기 중)")
        else:
            print(f"[QUANT TERMINAL]  완벽 설치: {pkg}")

    if missing:
        print("[QUANT TERMINAL] ⚙️ 미설치된 패키지들의 전량 자동 설치를 개시합니다...")
        ok = _qt_pip_install(missing)
        if not ok:
            print("\n[QUANT TERMINAL] 🛑 필수 패키지 자동 설치 도중 예상치 못한 오류가 발생했습니다.")
            print("[QUANT TERMINAL] 아래 명령어를 관리자 권한 터미널에 직접 입력하여 설치해 주세요:")
            print(f"   {_sys.executable} -m pip install -U " + " ".join(missing))
            input("[QUANT TERMINAL] 종료하려면 엔터를 누르세요...")
            _sys.exit(1)
        else:
            print("[QUANT TERMINAL] 🎉 모든 패키지 설치 완료! 검증 및 정규화 단계를 시작합니다.")

    print("[QUANT TERMINAL] ===================================================")
    print("[QUANT TERMINAL]  시스템 환경 양호. 인공지능 트레이딩 터미널 기동 준비 완료!")
    print("[QUANT TERMINAL] ===================================================")

    # Detect if already running inside Streamlit.
    running_in_streamlit = False
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx as _qt_get_ctx
        running_in_streamlit = _qt_get_ctx() is not None
    except Exception:
        running_in_streamlit = False

    # If user double-clicked / ran python file, start Streamlit server.
    if not running_in_streamlit and _os.environ.get("QT_STREAMLIT_CHILD") != "1":
        print("[QUANT TERMINAL] Streamlit 독립 실행 서버를 구동합니다...")
        print("[QUANT TERMINAL] 로컬 웹 포트: http://localhost:8501")
        env = dict(_os.environ)
        env["QT_STREAMLIT_CHILD"] = "1"
        cmd = [_sys.executable, "-m", "streamlit", "run", _os.path.abspath(__file__), "--server.port", "8501"]
        code = _subprocess.call(cmd, env=env)
        _sys.exit(code)


_qt_bootstrap()

# ──────────────────────────────────────────────────────────────
# APPLICATION CODE STARTS BELOW
# ──────────────────────────────────────────────────────────────

"""
QUANT TERMINAL PRO — All-in-One 통합 버전
실행: streamlit run app_all_in_one.py
"""


# ═══════════════════════════════════════════════════════════════
# APP MAIN — Core application logic
# ═══════════════════════════════════════════════════════════════


# app_all_in_one.py

# -*- coding: utf-8 -*-

import numpy as np

import pandas as pd

import html

import json

import re

import textwrap

import warnings

from importlib.metadata import PackageNotFoundError, version as pkg_version

from datetime import datetime, timedelta

from io import BytesIO, StringIO

from pathlib import Path

from typing import Dict, List, Optional, Tuple

import plotly.graph_objects as go

import streamlit as st

import yfinance as yf

from plotly.subplots import make_subplots

# analysis_upgrade functions defined below in this file


# =============================================================================
# [POSITION_COMMENT_GUIDE] 차트 박스/풍선도움말 좌표 수정 빠른 검색 가이드
# -----------------------------------------------------------------------------
# 이 파일에는 모든 Plotly annotation 위치 근처에 [BOXPOS_###] 주석을 달아두었습니다.
# 검색 방법:
#   0) 차트 제목으로 바로 찾기  : 메인 차트 / Fibonacci Master / 🎓 엘리트 마스터 전용 종합 지표 차트 / 엘리어트 프랙탈 멀티사이클 차트 / 기업 펀더멘털 분석
#   1) 전체 박스 목록 보기      : BOXPOS_
#   2) 메인차트 박스만 찾기     : BOXPOS_ + MAIN 또는 POSFUNC_MAIN_CHART
#   3) 엘리트 차트 박스만 찾기  : BOXPOS_ + ELITE 또는 POSFUNC_ELITE_CHART
#   4) 피보나치 차트 박스 찾기  : BOXPOS_ + FIB
#   5) 엘리어트 차트 박스 찾기  : BOXPOS_ + ELLIOTT
#   6) 공통 배너/현재가 박스    : POSFUNC_ROW_BANNER / POSFUNC_FIGURE_BANNER / POSFUNC_CURRENT_MARKER
#
# 좌표 해석:
#   - xref='paper', yref='paper' : x/y가 0~1 비율입니다. x=0 왼쪽, x=1 오른쪽, y=0 아래, y=1 위.
#   - xref='x', yref='y'         : x는 날짜/시간, y는 가격 또는 지표값입니다.
#   - ax/ay                      : 화살표가 달린 풍선 박스의 픽셀 오프셋입니다.
#                                  ax>0 오른쪽, ax<0 왼쪽, ay>0 아래, ay<0 위로 이동합니다.
#   - xshift/yshift              : 현재 위치에서 픽셀 단위로 추가 이동합니다.
#   - xanchor/yanchor            : 박스의 어느 모서리를 x/y에 붙일지 결정합니다.
#
# 중요:
#   일부 풍선은 apply_smart_annotation_layout() 또는 route_callouts_to_right_blank_space()에서
#   최종 위치가 다시 조정됩니다. 개별 add_annotation의 x/y를 바꿨는데 화면이 안 바뀌면
# [CHART_TITLE_SEARCH_FUNC] 차트제목검색: 자동 재배치 엔진 / 메인 차트 / Fibonacci Master / 엘리트 마스터 전용 종합 지표 차트 / 패턴 차트
#   [POSFUNC_AUTO_LAYOUT], [AUTO_LAYOUT_DATA_X_SLOTS], [ROUTE_CALLOUT_TOP_SLOTS_PC]를 검색하세요.
# =============================================================================
BOOT_VERSION_FILE = Path(__file__).resolve().with_name("VERSION")

# =============================================================================
# 초보자용 코드 수정 가이드 (코딩을 몰라도 이 주석만 보면 수정 가능)
# -----------------------------------------------------------------------------
# 이 파일은 주식 분석 어플 전체 코드입니다.
# 아래 항목들만 찾아 수정하면, UI/차트 스타일을 비교적 안전하게 바꿀 수 있습니다.
#
# [1] 여백(Margin)
# - 보통 margin=dict(l=왼쪽, r=오른쪽, t=위, b=아래) 형태로 적혀 있습니다.
# - 숫자가 클수록 해당 방향의 빈 공간이 커집니다.
# - 예) r=40 -> 오른쪽 여백 40픽셀
# - 차트를 더 화면 가득 채우고 싶으면 보통 r 값을 줄입니다.
#
# [2] 차트 높이(Height)
# - height=900 같은 형식으로 적혀 있습니다.
# - 숫자가 클수록 차트가 세로로 커집니다.
# - 모바일/PC를 따로 나누는 경우: height=(700 if mobile else 960)
#
# [3] 색상(Color)
# - '#ff4d6d' 같은 형식 = HEX 색상 코드
# - 'rgba(255,77,109,0.8)' 같은 형식 = RGB + 투명도(마지막 0.8)
# - 선/글자/배경색 모두 이런 형식으로 바꿀 수 있습니다.
#
# [4] 폰트 크기/굵기
# - font=dict(size=12, color='white') 형태로 자주 나옵니다.
# - size 숫자를 키우면 글자가 커집니다.
# - 굵기는 HTML 제목/주석에서 <b>...</b> 로 처리한 경우가 많습니다.
#
# [5] 제목(Title)
# - title=dict(text='제목', ...) 또는
# - add_figure_banner(... title, ...) / add_row_banner(... title, ...)
#   로 차트 제목이 표시됩니다.
# - 이 앱은 Plotly 기본 제목보다, 왼쪽 상단 커스텀 제목 배너를 더 많이 사용합니다.
#
# [6] 범례(Legend)
# - showlegend=False : Plotly 기본 범례 숨김
# - showlegend=True  : Plotly 기본 범례 표시
# - 현재 앱은 대부분 add_figure_banner / add_row_banner 로
#   왼쪽 상단 범례를 직접 표시하도록 정리되어 있습니다.
#
# [7] 기간 표기 / 설명 문구
# - period_text = '2025-01-01 ~ 2026-06-30' 같은 문자열이 차트 배너에 들어갑니다.
# - add_row_banner(..., period_text) 또는 add_figure_banner(..., note='설명') 를 수정하면 됩니다.
#
# [8] 수정 후 꼭 확인할 것
# - 괄호 (), 대괄호 [], 중괄호 {} 짝이 맞아야 합니다.
# - 쉼표 , 하나 빠져도 에러가 납니다.
# - 문자열은 '작은따옴표' 또는 "큰따옴표" 로 감싸야 합니다.
#
# [9] 가장 자주 수정하게 되는 함수
# - add_figure_banner(...) : 단일 차트의 왼쪽 상단 제목/범례 박스
# - add_row_banner(...)    : 멀티 서브차트 각 패널의 제목/범례 박스
# - apply_smart_annotation_layout(...) : 말풍선/주석/여백 자동 정리
# - render_main_chart(...)             : 메인 차트
# - render_fibonacci_chart(...)        : 피보나치 차트
# - render_elite_technique_charts(...) : 엘리트 종합 지표 차트
# - render_pattern_chart(...)          : 패턴 차트
# - render_elliott_chart(...)          : 엘리어트 차트
#
# [10] 안전한 수정 방법 추천
# - 한 번에 여러 군데 수정하지 말고, 1개 항목만 바꾼 뒤 실행 확인
# - 먼저 숫자만 바꿔보기 (예: r=40 -> r=20)
# - 그 다음 색상, 텍스트를 수정
# =============================================================================

# =============================================================================
# 초보자 전용: 한눈에 보는 UI/차트 수정 설정값 모음
# -----------------------------------------------------------------------------
# 코딩을 몰라도 아래 숫자/색상만 바꾸면 앱의 겉모습을 쉽게 튜닝할 수 있도록 만든 구역입니다.
#
# 사용법
# 1) 숫자를 조금씩만 바꾸고 실행해보세요.
# 2) 색상은 '#ffffff' 또는 'rgba(255,255,255,0.8)' 형식으로 바꾸면 됩니다.
# 3) 헷갈리면 원래 값을 메모해두고 수정하세요.
#
# 자주 바꾸는 항목
# - CHART_MARGIN_* : 차트 바깥 여백
# - CHART_TITLE_SIZE / CHART_FONT_SIZE : 제목/기본 글자 크기
# - BANNER_* : 왼쪽 상단 제목/범례 박스 스타일
# - COLOR_* : 상승/하락/강조 색상
# - MOBILE_* : 모바일에서 글자/범례 축약 정도
# =============================================================================
UI_TUNE = {
    # 공통 차트 여백: l=왼쪽, r=오른쪽, t=위, b=아래
    'CHART_MARGIN_LEFT': 35,
    'CHART_MARGIN_RIGHT': 24,
    'CHART_MARGIN_TOP': 80,
    'CHART_MARGIN_BOTTOM': 50,

    # 개별 차트 오른쪽 여백/상단 여백/하단 여백 세부 조정
    'MAIN_MARGIN_RIGHT': 24,
    'ELITE_MARGIN_RIGHT': 24,
    'FIB_MARGIN_RIGHT': 24,
    'INTRA_MARGIN_RIGHT': 20,
    'ELLIOTT_MARGIN_RIGHT': 24,
    'PATTERN_MARGIN_RIGHT': 28,

    'MAIN_MARGIN_TOP': 88,
    'ELITE_MARGIN_TOP': 75,
    'FIB_MARGIN_TOP': 70,
    'INTRA_MARGIN_TOP': 40,
    'ELLIOTT_MARGIN_TOP': 88,

    # 개별 차트 제목/배너 글자 크기
    'MAIN_BANNER_FONT_SIZE': 11,
    'ELITE_BANNER_FONT_SIZE': 11,
    'FIB_BANNER_FONT_SIZE': 11,
    'INTRA_BANNER_FONT_SIZE': 11,
    'ELLIOTT_BANNER_FONT_SIZE': 11,

    # 공통 글자 크기
    'CHART_TITLE_SIZE_PC': 18,
    'CHART_TITLE_SIZE_MOBILE': 13,
    'CHART_FONT_SIZE_PC': 12,
    'CHART_FONT_SIZE_MOBILE': 10,
    'LEGEND_FONT_SIZE': 11,

    # 배너(왼쪽 상단 제목/범례 박스) 위치/스타일
    'BANNER_X': 0.006,          # 작을수록 더 왼쪽
    'BANNER_Y': 0.995,          # 클수록 더 위쪽
    'BANNER_BG': 'rgba(5,9,17,0.88)',
    'BANNER_BORDER': 'rgba(51,65,85,0.95)',
    'BANNER_BORDER_WIDTH': 1,
    'BANNER_PAD_PC': 5,
    'BANNER_PAD_MOBILE': 4,

    # 차트 기본 색상 가이드
    'COLOR_UP': '#ff4d6d',      # 상승/매수 계열
    'COLOR_DOWN': '#4dabf7',    # 하락/매도 계열
    'COLOR_ACCENT': '#63b3ed',  # 강조색
    'COLOR_WARN': '#ffd166',    # 경고/주의색

    # 모바일 축약 규칙
    'MOBILE_MAX_ITEMS_PER_LINE': 3,
    'PC_MAX_ITEMS_PER_LINE': 4,
    'MOBILE_TITLE_MAX_CHARS': 26,
    'PC_TITLE_MAX_CHARS': 42,
    'MOBILE_NOTE_MAX_CHARS': 24,
    'PC_NOTE_MAX_CHARS': 44,
}

# 초보자 팁:
# - 오른쪽 여백이 크면 CHART_MARGIN_RIGHT 숫자를 줄여보세요.
# - 제목이 너무 크면 CHART_TITLE_SIZE_PC 값을 줄이세요.
# - 배너 배경색을 바꾸고 싶으면 BANNER_BG 색상을 바꾸세요.
# - 상승/하락 색상을 바꾸고 싶으면 COLOR_UP / COLOR_DOWN 을 바꾸세요.

# 추천 프리셋 사용법
# - 프리셋 A = 차트를 더 넓게 보이게 하는 스타일
# - 프리셋 B = 제목/글자를 더 크게 보여주는 스타일
# - 프리셋 C = 모바일 화면에서 보기 좋게 조정하는 스타일
# - 적용 방법: 각 차트 블록의 프리셋 예시 숫자를 현재값에 그대로 반영하면 됩니다.

# 가장 많이 하는 수정 예시
# 1) 차트를 더 넓게 보이게 하기 -> 각 차트의 MARGIN_RIGHT 숫자를 줄이기
# 2) 제목을 크게 만들기      -> TITLE_SIZE_PC 숫자를 키우기
# 3) 전체 글자를 키우기      -> FONT_SIZE_PC 숫자를 키우기
# 4) 배너 글자를 키우기      -> BANNER_FONT_SIZE 숫자를 키우기
# 5) 배너 색상을 바꾸기      -> BANNER_BG / BANNER_BORDER 색상 바꾸기

# 주석 읽는 법
# - 현재값=...   : 지금 적용 중인 값
# - 추천 a~b     : 초보자가 무난하게 바꾸기 좋은 범위
# - 효과 ...     : 숫자/색상을 바꾸면 화면에서 어떤 변화가 생기는지 설명

# 초보자용 수정 템플릿 예시
# - 메인차트 오른쪽 여백 줄이기: MAIN_TUNE -> 'MARGIN_RIGHT' 숫자를 줄이기
# - 엘리트차트 제목 키우기: ELITE_TUNE -> 'TITLE_SIZE_PC' 숫자를 키우기
# - 피보차트 글자 키우기: FIB_TUNE -> 'FONT_SIZE_PC' 숫자를 키우기
# - 분봉차트 배너 키우기: INTRA_TUNE -> 'BANNER_FONT_SIZE' 숫자를 키우기

# 초보자용 숫자 수정 규칙
# - 여백(MARGIN): 숫자를 줄이면 차트가 넓어지고, 키우면 빈 공간이 늘어납니다.
# - 글자 크기(SIZE): 숫자를 키우면 글자가 커집니다.
# - 색상(BG/BORDER): '#ffffff' 또는 'rgba(255,255,255,0.8)' 형식으로 바꿀 수 있습니다.
# - 잘 모르겠으면 1~2 단위씩만 조금씩 바꿔보세요.

# =============================================================================
# 차트별 독립 튜닝 설정
# -----------------------------------------------------------------------------
# 아래 설정은 각 차트별로 완전히 독립적으로 수정할 수 있도록 만든 구역입니다.
# 예를 들어 메인차트만 오른쪽 여백을 줄이고 싶으면 MAIN_TUNE['MARGIN_RIGHT']만 수정하면 됩니다.
# =============================================================================
MAIN_TUNE = {
    # [메인차트-튜닝]
    # [메인차트-프리셋]
    # 프리셋 A (넓게 보기): MARGIN_RIGHT 24 -> 16 / TITLE_SIZE_PC 18 유지 / FONT_SIZE_PC 12 유지
    # 프리셋 B (글자 크게): TITLE_SIZE_PC 18 -> 22 / FONT_SIZE_PC 12 -> 14 / BANNER_FONT_SIZE 11 -> 13
    # 프리셋 C (모바일 최적화): TITLE_SIZE_MOBILE 13 -> 14 / FONT_SIZE_MOBILE 10 -> 11
    # [메인차트-튜닝]
    # 이 블록을 바꿔도 다른 차트에는 영향이 없습니다.
    # 권장 범위: MARGIN_RIGHT 10~40 / TITLE_SIZE_PC 16~24 / FONT_SIZE_PC 10~14 / BANNER_FONT_SIZE 10~14
    # 예시1) 오른쪽 여백 줄이기: 'MARGIN_RIGHT': 24 -> 16
    # 예시2) 제목 키우기: 'TITLE_SIZE_PC': 18 -> 22
    # 예시3) 글자 키우기: 'FONT_SIZE_PC': 12 -> 13
    # 예시4) 배너 키우기: 'BANNER_FONT_SIZE': 11 -> 13

    # [메인차트-여백]
    'MARGIN_LEFT': UI_TUNE['CHART_MARGIN_LEFT'],     # 현재값=UI_TUNE['CHART_MARGIN_LEFT'] / 추천 20~60 / 키우면 왼쪽 공간이 넓어짐
    'MARGIN_RIGHT': UI_TUNE['MAIN_MARGIN_RIGHT'],   # 현재값=UI_TUNE['MAIN_MARGIN_RIGHT'] / 추천 10~40 / 줄이면 차트가 더 넓어짐
    'MARGIN_TOP': UI_TUNE['MAIN_MARGIN_TOP'],        # 현재값=UI_TUNE['MAIN_MARGIN_TOP'] / 추천 50~110 / 키우면 제목·배너 공간이 넓어짐
    'MARGIN_BOTTOM': 58,                             # 현재값=58 / 추천 35~80 / 키우면 X축 아래 공간이 넓어짐

    # [메인차트-제목]
    'TITLE_SIZE_PC': UI_TUNE['CHART_TITLE_SIZE_PC'], # 현재값=UI_TUNE['CHART_TITLE_SIZE_PC'] / 추천 16~24 / 키우면 PC 제목이 커짐
    'TITLE_SIZE_MOBILE': UI_TUNE['CHART_TITLE_SIZE_MOBILE'], # 현재값=UI_TUNE['CHART_TITLE_SIZE_MOBILE'] / 추천 11~18 / 키우면 모바일 제목이 커짐

    # [메인차트-글자]
    'FONT_SIZE_PC': UI_TUNE['CHART_FONT_SIZE_PC'],   # 현재값=UI_TUNE['CHART_FONT_SIZE_PC'] / 추천 10~14 / 키우면 PC 글자가 커짐
    'FONT_SIZE_MOBILE': UI_TUNE['CHART_FONT_SIZE_MOBILE'],   # 현재값=UI_TUNE['CHART_FONT_SIZE_MOBILE'] / 추천 9~12 / 키우면 모바일 글자가 커짐

    # [메인차트-배너]
    'BANNER_FONT_SIZE': UI_TUNE['MAIN_BANNER_FONT_SIZE'], # 현재값=UI_TUNE['MAIN_BANNER_FONT_SIZE'] / 추천 10~14 / 키우면 배너 글자가 커짐
    'BANNER_BG': UI_TUNE['BANNER_BG'],               # 현재값=UI_TUNE['BANNER_BG'] / 어두운색 권장 / 바꾸면 배너 배경색 변경
    'BANNER_BORDER': UI_TUNE['BANNER_BORDER'],       # 현재값=UI_TUNE['BANNER_BORDER'] / 배경보다 조금 밝게 권장 / 바꾸면 배너 테두리색 변경
}

ELITE_TUNE = {
    # [엘리트차트-튜닝]
    # [엘리트차트-프리셋]
    # 프리셋 A (넓게 보기): MARGIN_RIGHT 24 -> 14
    # 프리셋 B (글자 크게): TITLE_SIZE_PC 18 -> 21 / FONT_SIZE_PC 12 -> 13 / BANNER_FONT_SIZE 11 -> 12
    # 프리셋 C (모바일 최적화): TITLE_SIZE_MOBILE 13 -> 14 / FONT_SIZE_MOBILE 10 -> 11
    # [엘리트차트-튜닝]
    # 이 블록은 엘리트 마스터 전용 종합 지표 차트에만 적용됩니다.
    # 권장 범위: MARGIN_RIGHT 10~35 / TITLE_SIZE_PC 16~24 / FONT_SIZE_PC 10~14 / BANNER_FONT_SIZE 10~14
    # 예시1) 오른쪽 여백 줄이기: 'MARGIN_RIGHT': 24 -> 14
    # 예시2) 제목 키우기: 'TITLE_SIZE_PC': 18 -> 21
    # 예시3) 배너 글자 키우기: 'BANNER_FONT_SIZE': 11 -> 12

    # [엘리트차트-여백]
    'MARGIN_LEFT': UI_TUNE['CHART_MARGIN_LEFT'],
    'MARGIN_RIGHT': UI_TUNE['ELITE_MARGIN_RIGHT'],  # 현재값=UI_TUNE['ELITE_MARGIN_RIGHT'] / 추천 10~35 / 줄이면 엘리트차트가 더 넓어짐
    'MARGIN_TOP': UI_TUNE['ELITE_MARGIN_TOP'],
    'MARGIN_BOTTOM': 50,

    # [엘리트차트-제목]
    'TITLE_SIZE_PC': UI_TUNE['CHART_TITLE_SIZE_PC'],
    'TITLE_SIZE_MOBILE': UI_TUNE['CHART_TITLE_SIZE_MOBILE'],

    # [엘리트차트-글자]
    'FONT_SIZE_PC': UI_TUNE['CHART_FONT_SIZE_PC'],
    'FONT_SIZE_MOBILE': UI_TUNE['CHART_FONT_SIZE_MOBILE'],

    # [엘리트차트-배너]
    'BANNER_FONT_SIZE': UI_TUNE['ELITE_BANNER_FONT_SIZE'],
    'BANNER_BG': UI_TUNE['BANNER_BG'],
    'BANNER_BORDER': UI_TUNE['BANNER_BORDER'],
}

FIB_TUNE = {
    # [피보차트-튜닝]
    # [피보차트-프리셋]
    # 프리셋 A (넓게 보기): MARGIN_RIGHT 24 -> 14
    # 프리셋 B (글자 크게): TITLE_SIZE_PC 18 -> 20 / FONT_SIZE_PC 12 -> 13 / BANNER_FONT_SIZE 11 -> 12
    # 프리셋 C (모바일 최적화): TITLE_SIZE_MOBILE 13 -> 14 / FONT_SIZE_MOBILE 10 -> 11
    # [피보차트-튜닝]
    # 피보나치 차트만 여백/제목/폰트를 따로 바꾸고 싶을 때 수정하세요.
    # 권장 범위: MARGIN_RIGHT 10~35 / TITLE_SIZE_PC 16~24 / FONT_SIZE_PC 10~14 / BANNER_FONT_SIZE 10~14
    # 예시1) 제목 키우기: 'TITLE_SIZE_PC': 18 -> 20
    # 예시2) 글자 키우기: 'FONT_SIZE_PC': 12 -> 13
    # 예시3) 배너 글자 키우기: 'BANNER_FONT_SIZE': 11 -> 12

    # [피보차트-여백]
    'MARGIN_LEFT': UI_TUNE['CHART_MARGIN_LEFT'],
    'MARGIN_RIGHT': UI_TUNE['FIB_MARGIN_RIGHT'],  # 현재값=UI_TUNE['FIB_MARGIN_RIGHT'] / 추천 10~35 / 줄이면 피보차트가 더 넓어짐
    'MARGIN_TOP': UI_TUNE['FIB_MARGIN_TOP'],
    'MARGIN_BOTTOM': 50,

    # [피보차트-제목]
    'TITLE_SIZE_PC': UI_TUNE['CHART_TITLE_SIZE_PC'],
    'TITLE_SIZE_MOBILE': UI_TUNE['CHART_TITLE_SIZE_MOBILE'],

    # [피보차트-글자]
    'FONT_SIZE_PC': UI_TUNE['CHART_FONT_SIZE_PC'],
    'FONT_SIZE_MOBILE': UI_TUNE['CHART_FONT_SIZE_MOBILE'],

    # [피보차트-배너]
    'BANNER_FONT_SIZE': UI_TUNE['FIB_BANNER_FONT_SIZE'],
    'BANNER_BG': UI_TUNE['BANNER_BG'],
    'BANNER_BORDER': UI_TUNE['BANNER_BORDER'],
}

INTRA_TUNE = {
    # [분봉차트-튜닝]
    # [분봉차트-프리셋]
    # 프리셋 A (넓게 보기): MARGIN_RIGHT 20 -> 12
    # 프리셋 B (글자 크게): FONT_SIZE_PC 12 -> 13 / BANNER_FONT_SIZE 11 -> 12
    # 프리셋 C (모바일 최적화): FONT_SIZE_MOBILE 10 -> 11
    # [분봉차트-튜닝]
    # 실시간 분봉 차트만 별도로 조정하고 싶을 때 수정하세요.
    # 권장 범위: MARGIN_RIGHT 10~30 / FONT_SIZE_PC 10~14 / BANNER_FONT_SIZE 10~14
    # 예시1) 오른쪽 여백 줄이기: 'MARGIN_RIGHT': 20 -> 12
    # 예시2) 글자 키우기: 'FONT_SIZE_PC': 12 -> 13
    # 예시3) 배너 글자 키우기: 'BANNER_FONT_SIZE': 11 -> 12

    # [분봉차트-여백]
    'MARGIN_LEFT': 45,
    'MARGIN_RIGHT': UI_TUNE['INTRA_MARGIN_RIGHT'],  # 현재값=UI_TUNE['INTRA_MARGIN_RIGHT'] / 추천 10~30 / 줄이면 분봉차트가 더 넓어짐
    'MARGIN_TOP': UI_TUNE['INTRA_MARGIN_TOP'],
    'MARGIN_BOTTOM': 45,

    # [분봉차트-글자]
    'FONT_SIZE_PC': UI_TUNE['CHART_FONT_SIZE_PC'],
    'FONT_SIZE_MOBILE': UI_TUNE['CHART_FONT_SIZE_MOBILE'],

    # [분봉차트-배너]
    'BANNER_FONT_SIZE': UI_TUNE['INTRA_BANNER_FONT_SIZE'],
    'BANNER_BG': UI_TUNE['BANNER_BG'],
    'BANNER_BORDER': UI_TUNE['BANNER_BORDER'],
}

ELLIOTT_TUNE = {
    # [엘리어트차트-튜닝]
    # [엘리어트차트-프리셋]
    # 프리셋 A (넓게 보기): MARGIN_RIGHT 24 -> 16
    # 프리셋 B (글자 크게): TITLE_SIZE_PC 18 -> 20 / FONT_SIZE_PC 12 -> 13 / BANNER_FONT_SIZE 11 -> 12
    # 프리셋 C (모바일 최적화): TITLE_SIZE_MOBILE 13 -> 14 / FONT_SIZE_MOBILE 10 -> 11
    # [엘리어트차트-튜닝]
    # 엘리어트/프랙탈 차트 전용 설정입니다.
    # 권장 범위: MARGIN_RIGHT 10~35 / TITLE_SIZE_PC 16~24 / FONT_SIZE_PC 10~14 / BANNER_FONT_SIZE 10~14
    # 예시1) 제목 키우기: 'TITLE_SIZE_PC': 18 -> 20
    # 예시2) 오른쪽 여백 줄이기: 'MARGIN_RIGHT': 24 -> 16
    # 예시3) 배너 글자 키우기: 'BANNER_FONT_SIZE': 11 -> 12

    # [엘리어트차트-여백]
    'MARGIN_LEFT': UI_TUNE['CHART_MARGIN_LEFT'],
    'MARGIN_RIGHT': UI_TUNE['ELLIOTT_MARGIN_RIGHT'],  # 현재값=UI_TUNE['ELLIOTT_MARGIN_RIGHT'] / 추천 10~35 / 줄이면 엘리어트차트가 더 넓어짐
    'MARGIN_TOP': UI_TUNE['ELLIOTT_MARGIN_TOP'],
    'MARGIN_BOTTOM': 58,

    # [엘리어트차트-제목]
    'TITLE_SIZE_PC': UI_TUNE['CHART_TITLE_SIZE_PC'],
    'TITLE_SIZE_MOBILE': UI_TUNE['CHART_TITLE_SIZE_MOBILE'],

    # [엘리어트차트-글자]
    'FONT_SIZE_PC': UI_TUNE['CHART_FONT_SIZE_PC'],
    'FONT_SIZE_MOBILE': UI_TUNE['CHART_FONT_SIZE_MOBILE'],

    # [엘리어트차트-배너]
    'BANNER_FONT_SIZE': UI_TUNE['ELLIOTT_BANNER_FONT_SIZE'],
    'BANNER_BG': UI_TUNE['BANNER_BG'],
    'BANNER_BORDER': UI_TUNE['BANNER_BORDER'],
}

PATTERN_TUNE = {
    # [패턴차트-튜닝]
    # [패턴차트-프리셋]
    # 프리셋 A (넓게 보기): MARGIN_RIGHT 28 -> 18
    # 프리셋 B (글자 크게): FONT_SIZE_PC 12 -> 13 / BANNER_FONT_SIZE 11 -> 12
    # 프리셋 C (모바일 최적화): FONT_SIZE_MOBILE 10 -> 11
    # [패턴차트-튜닝]
    # 패턴 분석 차트(삼각수렴/박스권 등) 전용 설정입니다.
    # 권장 범위: MARGIN_RIGHT 10~40 / FONT_SIZE_PC 10~14 / BANNER_FONT_SIZE 10~14
    # 예시1) 오른쪽 여백 줄이기: 'MARGIN_RIGHT': 28 -> 18
    # 예시2) 글자 키우기: 'FONT_SIZE_PC': 12 -> 13
    # 예시3) 배너 글자 키우기: 'BANNER_FONT_SIZE': 11 -> 12

    # [패턴차트-여백]
    'MARGIN_LEFT': UI_TUNE['CHART_MARGIN_LEFT'],
    'MARGIN_RIGHT': UI_TUNE['PATTERN_MARGIN_RIGHT'],  # 현재값=UI_TUNE['PATTERN_MARGIN_RIGHT'] / 추천 10~40 / 줄이면 패턴차트가 더 넓어짐
    'MARGIN_TOP': 95,
    'MARGIN_BOTTOM': 60,

    # [패턴차트-글자]
    'FONT_SIZE_PC': UI_TUNE['CHART_FONT_SIZE_PC'],
    'FONT_SIZE_MOBILE': UI_TUNE['CHART_FONT_SIZE_MOBILE'],

    # [패턴차트-배너]
    'BANNER_FONT_SIZE': UI_TUNE['MAIN_BANNER_FONT_SIZE'],
    'BANNER_BG': UI_TUNE['BANNER_BG'],
    'BANNER_BORDER': UI_TUNE['BANNER_BORDER'],
}

# 검색 키워드 예시
# [메인차트-튜닝], [엘리트차트-튜닝], [피보차트-튜닝], [분봉차트-튜닝], [엘리어트차트-튜닝]
#
# =============================================================================
# 코드 수정 지도 (이 파일 안에서 검색해서 바로 이동)
# 빠른 검색 키워드 모음
# - 여백만 바꾸고 싶다       -> '메인차트-여백', '엘리트차트-여백', '피보차트-여백' 검색
# - 제목만 바꾸고 싶다       -> '메인차트-제목', '엘리트차트-제목' 검색
# - 글자크기만 바꾸고 싶다   -> '메인차트-글자', '분봉차트-글자' 검색
# - 배너색/배너글자 바꾸기   -> '메인차트-배너', '엘리트차트-배너' 검색

# -----------------------------------------------------------------------------
# 1) 메인차트 수정 위치      -> MAIN_TUNE 또는 [메인차트-튜닝] 검색
# 2) 엘리트차트 수정 위치    -> ELITE_TUNE 또는 [엘리트차트-튜닝] 검색
# 3) 피보차트 수정 위치      -> FIB_TUNE 또는 [피보차트-튜닝] 검색
# 4) 분봉차트 수정 위치      -> INTRA_TUNE 검색
# 5) 엘리어트차트 수정 위치  -> ELLIOTT_TUNE 또는 [엘리어트차트-튜닝] 검색
# 6) 패턴차트 수정 위치      -> PATTERN_TUNE 또는 [패턴차트-튜닝] 검색
#
# 바꾸는 항목 뜻
# - MARGIN_RIGHT   : 오른쪽 여백 (권장 10~40)
# - MARGIN_TOP     : 위쪽 여백 (권장 40~110)
# - MARGIN_BOTTOM  : 아래쪽 여백 (권장 35~80)
# - TITLE_SIZE_PC  : PC 제목 크기 (권장 16~24)
# - FONT_SIZE_PC   : PC 기본 글자 크기 (권장 10~14)
# - BANNER_FONT_SIZE : 배너 글자 크기 (권장 10~14)
#
# 초보자 추천 수정 순서
# 1. 오른쪽 여백 -> 2. 제목 크기 -> 3. 본문 글자 크기 -> 4. 배너 글자 크기
# =============================================================================


try:
    APP_VERSION = BOOT_VERSION_FILE.read_text(encoding="utf-8-sig").strip() if BOOT_VERSION_FILE.exists() else "22.0F"
except Exception:
    APP_VERSION = "22.0F"

# ── [HTS 고도화] 증권사 스타일 동적 X축 라벨용 tickformatstops 정의 ──
HTS_TICKFORMATSTOPS = [
    dict(dtickrange=[None, 1000], value="%H:%M:%S"),
    dict(dtickrange=[1000, 60000], value="%H:%M"),
    dict(dtickrange=[60000, 3600000], value="%H:%M"),
    dict(dtickrange=[3600000, 86400000], value="%m/%d %H:%M"),        # 분봉에서 날짜가 바뀌는 시점 고려
    dict(dtickrange=[86400000, 604800000], value="%m/%d"),            # 일봉 1주일 미만 -> "06/25"
    dict(dtickrange=[604800000, 2630000000], value="%y/%m/%d"),        # 일봉 1개월 미만 -> "26/06/25"
    dict(dtickrange=[2630000000, 31536000000], value="%Y/%m"),         # 중기 주봉/일봉 -> "2026/06"
    dict(dtickrange=[31536000000, None], value="%Y")                    # 년봉/초장기 -> "2026"
]

warnings.filterwarnings("ignore")

try:

    import FinanceDataReader as fdr

    FDR_AVAILABLE = True

except Exception:

    FDR_AVAILABLE = False

# ══════════════════════════════════════════════════════════════════════

# PAGE / THEME

# ══════════════════════════════════════════════════════════════════════

st.set_page_config(

    page_title=f"QUANT TERMINAL PRO {APP_VERSION}",

    page_icon="◈",

    layout="wide",

    initial_sidebar_state="expanded",

)

P = {

    "bg_base": "#050911",

    "bg_surface": "#080e1a",

    "bg_panel": "#0a1220",

    "bg_card": "#0d1628",

    "bg_elev": "#111e30",

    "bg_side": "#060c18",

    "border1": "rgba(99,179,237,0.10)",

    "border2": "rgba(99,179,237,0.20)",

    "border3": "rgba(99,179,237,0.35)",

    "txt": "#e2ecf8",

    "txt2": "#9db4cf",

    "txt3": "#5a7a99",

    "accent": "#63b3ed",

    "up": "#ff4d6d",  # 상승: 빨간색 (한국식 표현)

    "dn": "#4dabf7",  # 하락: 파란색 (한국식 표현)

    "warn": "#ffd166",

    "ma20": "#f59e0b",

    "ma60": "#818cf8",

    "ma120": "#22d3ee",

    "ema9": "#fb923c",

    "vwap": "#f472b6",

    "bb": "rgba(96,165,250,0.95)",

    "fib_main": "#1e54ff",

    "fib_minor": "rgba(30,84,255,0.70)",

    "fib_zone": "rgba(30,84,255,0.05)",

    "fib_gold": "#fff3b0",

    "fib_gold2": "#ffe082",

    "fib_touch": "#ffd54f",

    "fib_touch_line": "#111111",

}

FONT_MONO = "'Pretendard', 'Pretendard JP', 'Segoe UI', 'Malgun Gothic', sans-serif"

FONT_UI = "'Pretendard', 'Pretendard JP', 'Segoe UI', 'Malgun Gothic', sans-serif"

def esc(x: object) -> str:

    return html.escape(str(x), quote=True)

def html_block(content: str) -> str:

    """Multi-line HTML safety helper: removes leading indentation that can turn blocks into markdown code fences."""

    return textwrap.dedent(content).strip()

def render_html(content: str) -> None:

    st.markdown(html_block(content), unsafe_allow_html=True)

def render_kpi_cards(cards: List[Dict], cols_per_row: int = 6) -> None:

    """Native-first KPI renderer. Uses Streamlit containers/metrics for stability."""

    if not cards:

        return

    for i in range(0, len(cards), cols_per_row):

        row = cards[i:i + cols_per_row]

        cols = st.columns(len(row))

        for col, card in zip(cols, row):

            with col:

                with st.container(border=True):

                    title = str(card.get("title", ""))

                    help_text = str(card.get("help", ""))

                    mode = str(card.get("mode", "text"))

                    h1, h2 = st.columns([8, 1])

                    h1.markdown(f"<span style='font-size:0.98rem;color:{P['txt2']};letter-spacing:-0.01em;font-weight:800;line-height:1.35'>{title}</span>", unsafe_allow_html=True)

                    if help_text:

                        with h2.popover("❓"):

                            st.markdown(f"**💡 {title}**")

                            cur_val = str(card.get("value", "")).strip()

                            if cur_val:

                                st.caption(f"현재 값: {cur_val}")

                            st.markdown(help_text, unsafe_allow_html=True)

                    if mode == "metric":

                        st.metric(

                            label=title,

                            value=str(card.get("value", "")),

                            delta=card.get("delta"),

                            label_visibility="collapsed",

                        )

                    else:

                        value = str(card.get("value", ""))

                        sub = str(card.get("sub", ""))

                        st.markdown(f"<div style='font-size: 1.35rem; font-weight: 850; color: {P['txt']}; margin: 4px 0; line-height: 1.2;'>{value}</div>", unsafe_allow_html=True)

                        if sub:

                            st.markdown(f"<span style='font-size:0.82rem;color:{P['txt2']}'>{sub}</span>", unsafe_allow_html=True)

def htmlish_to_markdown(text: str) -> str:

    out = html.unescape(str(text))

    out = re.sub(r"<br\s*/?>", "\n\n", out, flags=re.IGNORECASE)

    out = re.sub(r"</?strong>", "**", out, flags=re.IGNORECASE)

    out = re.sub(r"</?b>", "**", out, flags=re.IGNORECASE)

    out = re.sub(r"<[^>]+>", "", out)

    out = re.sub(r"\n{3,}", "\n\n", out)

    return out.strip()

def render_section_title(title: str, caption: str = "") -> None:

    st.markdown(f"#### {title}")

    if caption:

        st.caption(caption)

def render_report_card(title: str, body: str, icon: str = "") -> None:

    with st.container(border=True):

        ttl = f"{icon} {title}".strip()

        st.markdown(f"**{ttl}**")

        st.markdown(htmlish_to_markdown(body))

def render_info_lines(title: str, lines: List[str], icon: str = "") -> None:

    with st.container(border=True):

        ttl = f"{icon} {title}".strip()

        st.markdown(f"**{ttl}**")

        for line in lines:

            st.markdown(f"- {line}")


# =============================================================================
# [CHART_MESSAGE_GUIDE] 차트별 박스/풍선 의미 설명 패널
# -----------------------------------------------------------------------------
# 각 차트 바로 하단에 "이 차트가 투자자에게 말하고 싶은 것"을 표시합니다.
# 여러 차트 설명이 한곳에 몰리지 않도록 각 render_draggable_plotly_chart() 호출 직후 배치합니다.
# 박스/풍선이 무엇을 의미하는지 모를 때 이 패널을 먼저 보면 됩니다.
# =============================================================================
CHART_BOX_MEANING_GUIDES = {
    "main": {
        "title": "메인 차트",
        "intent": "가격·추세·매물대·지지/저항·위험관리선을 한 화면에 모아 지금 매수/보유/방어 중 무엇을 우선해야 하는지 알려주는 종합 작전지도입니다.",
        "boxes": [
            "현재가/지금 행동 박스: 마지막 가격과 종합 판단을 요약합니다. 점수가 높으면 추세 추종, 낮으면 방어·관망을 우선합니다.",
            "지지/저항/피봇/CPR 박스: 가격이 멈추거나 튕길 가능성이 높은 기준선입니다. 위로 돌파하면 다음 저항, 아래로 이탈하면 다음 지지가 관심 구간입니다.",
            "POC·VAH·VAL·매물대 박스: 과거 거래가 많이 쌓인 가격대입니다. POC는 가장 거래가 많이 된 중심, VAH/VAL은 가치영역 상·하단입니다.",
            "AVWAP 박스: 최근 핵심 변곡점 이후 시장 참여자의 평균 매입단가에 가깝습니다. 현재가가 AVWAP 위면 매수자 우위, 아래면 물린 물량 부담을 의심합니다.",
            "SuperTrend·Chandelier·ATR 스탑 박스: 수익을 지키거나 손절을 판단하는 방어선입니다. 종가 이탈 여부가 중요합니다.",
            "긴급 매수/매도 풍선: 여러 지표가 동시에 같은 방향을 말할 때만 뜨는 강한 이벤트입니다. 단독 신호보다 거래량·추세선·지지/저항과 함께 확인합니다.",
        ],
        "message": [
            "이 차트는 '어디서 사야 하나'보다 먼저 '어디를 이탈하면 안 되는가'를 말합니다.",
            "현재가가 주요 매물대·AVWAP·SuperTrend 위에 있으면 보유 우위, 아래로 밀리면 비중 축소 또는 관망이 유리합니다.",
            "박스가 많아 보여도 핵심은 현재가와 가장 가까운 지지/저항 2~3개, 그리고 AVWAP·ATR 스탑입니다.",
        ],
    },
    "elite": {
        "title": "엘리트 마스터 전용 종합 지표 차트",
        "intent": "일목·볼린저·DMI/ADX·CCI/BI·MACD/RSI를 분리해 가격 상승이 실제 추세와 수급의 지지를 받는지 확인하는 검증 차트입니다.",
        "boxes": [
            "일목/볼린저 박스: 가격이 구름·기준선·밴드 안에서 안정적인지, 과열 돌파인지 봅니다.",
            "DMI/ADX 박스: 추세의 방향과 강도를 봅니다. +DI 우위와 ADX 상승은 추세 지속, -DI 우위는 방어 신호입니다.",
            "CCI/BI 박스: 단기 과열·침체와 큰손 수급 강도를 같이 봅니다. CCI 돌파와 BI 상승이 같이 나오면 신뢰도가 올라갑니다.",
            "MACD/RSI 박스: 모멘텀의 최종 확인입니다. RSI 50 위와 MACD 상방이면 상승 동조, 반대면 힘이 약해지는 구간입니다.",
        ],
        "message": [
            "메인차트가 '전장 지도'라면 이 차트는 '신호 검증실'입니다.",
            "가격만 오른 것이 아니라 DMI·CCI·MACD·RSI가 같이 따라오는지 확인하세요.",
            "상단 박스의 매수 문구가 떠도 하단 모멘텀이 꺾이면 추격보다 눌림 확인이 안전합니다.",
        ],
    },
    "fibonacci": {
        "title": "피보나치 핵심 반응 요약 / Fibonacci Master",
        "intent": "최근 주요 상승·하락 파동 안에서 현재가가 어느 되돌림/확장 구간에 있는지 보여주는 가격 레벨 지도입니다.",
        "boxes": [
            "현재가·황금비 위치 박스: 현재가가 0.382/0.5/0.618/0.786 중 어느 구간에 가까운지 알려줍니다.",
            "Fib 레벨 라벨: 조정 시 지지 후보, 상승 시 저항 또는 목표 후보입니다.",
            "중첩/컨플루언스 표시: 여러 피보 레벨·이평선·매물대가 겹치는 강한 반응 구간입니다.",
        ],
        "message": [
            "피보나치 차트는 정확한 예언보다 '반응이 나올 만한 가격대'를 알려줍니다.",
            "0.618 부근 지지 성공은 추세 지속 가능성, 0.786 이탈은 구조 훼손 가능성을 높입니다.",
            "레벨에 닿았다는 이유만으로 매수하지 말고, 캔들 반전·거래량·메인차트 지지와 함께 확인하세요.",
        ],
    },
    "elliott": {
        "title": "엘리어트 프랙탈 멀티사이클 차트",
        "intent": "가격 움직임을 상승파동·조정파동·하위파동으로 나눠 현재 위치가 추진 구간인지 쉬어가는 구간인지 추정합니다.",
        "boxes": [
            "파동 번호 라벨: 현재 구간이 몇 번째 상승/조정 파동 후보인지 표시합니다.",
            "Trap/조정파동 박스: 과열 뒤 흔들림 또는 속임수 돌파 가능성을 경고합니다.",
            "확장 목표 라벨: 파동이 이어질 때 도달 가능한 다음 목표 가격 후보입니다.",
        ],
        "message": [
            "엘리어트 차트는 단기 매매 신호보다 큰 흐름의 위치를 읽는 도구입니다.",
            "상승 3파·5파 후보에서는 추세 추종, 조정파동 후보에서는 추격보다 지지 확인이 중요합니다.",
        ],
    },
    "pattern": {
        "title": "차트 패턴 분석 (최신성 우선)",
        "intent": "삼각수렴·박스권·돌파·이탈 같은 최근 가격 구조를 찾아 다음 방향성이 어디서 확인되는지 알려줍니다.",
        "boxes": [
            "패턴 요약 박스: 현재 인식된 대표 패턴과 신뢰도, 방향성을 보여줍니다.",
            "돌파/이탈 풍선: 패턴의 경계선을 벗어난 지점을 표시합니다.",
            "패턴 종료 표시: 이미 소진된 패턴인지, 아직 대응 가능한 최신 패턴인지 구분합니다.",
        ],
        "message": [
            "패턴은 '방향이 확정된 것'이 아니라 '확인해야 할 경계선'을 제시합니다.",
            "돌파 후 거래량이 붙으면 신뢰도가 높고, 거래량 없는 돌파는 속임수일 수 있습니다.",
        ],
    },
    "cci_dmi_bi": {
        "title": "CCI+DMI+BI 단기 매매전략",
        "intent": "단기 매수 타이밍을 CCI 돌파, DMI 매도압력 완화, BI 수급선으로 동시에 확인합니다.",
        "boxes": [
            "강력매수 박스: CCI·DMI·BI 조건이 동시에 맞아 단기 진입 후보가 된 구간입니다.",
            "초기매수 관찰 박스: 아직 완전한 신호는 아니지만 관심을 둘 만한 초기 변화입니다.",
            "매도/관망 박스: 단기 힘이 꺾였거나 매도압력이 커지는 구간입니다.",
        ],
        "message": [
            "이 차트는 스윙보다 짧은 호흡의 매매 타이밍 확인용입니다.",
            "강력매수 박스가 떠도 메인차트 지지선 아래라면 신호를 낮게 평가하세요.",
        ],
    },
    "fundamental_range": {
        "title": "기업분석 52주 범위 차트",
        "intent": "현재가가 52주 고점과 저점 사이 어디에 있는지 보여줘 가격 부담과 회복 여지를 빠르게 판단합니다.",
        "boxes": ["저점/고점 라벨은 1년 가격 범위의 양끝, 현재 위치 풍선은 그 안에서 현재가의 상대 위치입니다."],
        "message": ["고점에 가까우면 추격 리스크, 저점에 가까우면 저평가 가능성과 추세 훼손 위험을 함께 봐야 합니다."],
    },
    "fundamental_radar": {
        "title": "기업 펀더멘털 5대 영역 종합 진단",
        "intent": "밸류에이션·수익성·성장성·재무안정성·배당을 한눈에 비교해 기업 체력을 평가합니다.",
        "boxes": ["중앙 점수 박스는 종합 펀더멘털 점수입니다. 영역별 축이 넓게 퍼질수록 해당 능력이 강합니다."],
        "message": ["기술적 차트가 매수 타이밍을 말한다면, 이 차트는 그 종목을 오래 들고 갈 체력이 있는지를 말합니다."],
    },
    "fundamental_trend": {
        "title": "연간 실적 추이",
        "intent": "매출·이익이 우상향하는지, 일시적 둔화인지 구조적 악화인지 확인합니다.",
        "boxes": ["최근 실적 풍선은 가장 최근 연도의 매출/이익 방향성을 요약합니다."],
        "message": ["주가 상승이 지속되려면 결국 실적 방향이 같이 좋아져야 합니다."],
    },
    "multifactor": {
        "title": "멀티팩터 계량 모형 종합 진단",
        "intent": "기술적·수급·피보나치·리스크 요소를 점수화해 종합 우호도를 보여줍니다.",
        "boxes": ["현재 종합 팩터 박스는 전체 점수의 압축 요약입니다. 60점 이상은 우호, 45점 이하는 방어 우선입니다."],
        "message": ["하나의 지표보다 여러 지표가 동시에 같은 방향을 말할 때 신뢰도가 올라갑니다."],
    },
    "scenario": {
        "title": "시나리오 대시보드",
        "intent": "상승·횡보·하락 시나리오 중 어느 쪽 확률이 높은지 보여줍니다.",
        "boxes": ["현재 우세 시나리오 풍선은 세 가지 시나리오 중 가장 가능성이 높은 방향을 표시합니다."],
        "message": ["확률이 높다는 것은 확정이 아니라 우선순위입니다. 손절선과 목표가를 함께 사용하세요."],
    },
    "backtest": {
        "title": "전략 백테스트",
        "intent": "현재 전략이 과거에 단순보유보다 나았는지, 손실폭은 감당 가능한지 확인합니다.",
        "boxes": ["현재 전략 위치 박스는 백테스트 종료 시점의 전략 수익 배율과 단순보유 대비 우열을 보여줍니다."],
        "message": ["백테스트는 미래 보장이 아니라 전략의 성격과 위험을 이해하는 용도입니다."],
    },
    "intraday": {
        "title": "엘리트 분봉단타 종합 차트",
        "intent": "분봉 기준으로 가격·거래대금·스토캐스틱을 묶어 단기 진입/청산 타이밍을 봅니다.",
        "boxes": ["현재 거래대금/스토캐스틱 박스는 단기 에너지와 과열·침체 위치를 보여줍니다."],
        "message": ["분봉 차트 신호는 빠르게 변하므로 일봉 지지/저항과 함께 사용해야 합니다."],
    },
}


def _as_lines(value) -> List[str]:
    """문자열/리스트/None을 설명 패널용 문장 리스트로 정규화합니다."""
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [str(x) for x in value if str(x).strip()]
    text = str(value).strip()
    if not text:
        return []
    # HTML br 또는 줄바꿈이 있으면 항목으로 분리
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    return [x.strip(" -•	") for x in text.splitlines() if x.strip(" -•	")]


def render_chart_box_meaning_panel(chart_key: str, expanded: bool = True, technical_lines=None, opinion_lines=None, conclusion: str = "") -> None:
    """각 차트 바로 하단에 현재 차트의 의미·의견·기술적 분석 결과를 개별 표시합니다."""
    guide = CHART_BOX_MEANING_GUIDES.get(chart_key)
    if not guide:
        return
    tech = _as_lines(technical_lines)
    opinions = _as_lines(opinion_lines) or guide.get("message", [])
    with st.container(border=True):
        st.markdown(f"**🧾 {guide['title']} — 현재 차트 해석 노트**")
        st.markdown(f"**① 현재 차트의 의미**  \n{guide['intent']}")
        if conclusion:
            st.markdown(f"**② 한 줄 의견**  \n{conclusion}")
        if tech:
            st.markdown("**③ 현재 기술적 분석 결과**")
            for item in tech:
                st.markdown(f"- {item}")
        if opinions:
            st.markdown("**④ 투자자에게 하고 싶은 말**")
            for item in opinions:
                st.markdown(f"- {item}")
        with st.expander("박스와 풍선의 역할 자세히 보기", expanded=expanded):
            st.markdown("**박스/풍선의 역할**")
            for item in guide.get("boxes", []):
                st.markdown(f"- {item}")


def render_dashboard_cards(cards: List[Dict], cols_per_row: int = 3) -> None:

    if not cards:

        return

    for i in range(0, len(cards), cols_per_row):

        row = cards[i:i + cols_per_row]

        cols = st.columns(len(row))

        for col, card in zip(cols, row):

            with col:

                with st.container(border=True):

                    head_cols = st.columns([8, 1])

                    head_cols[0].markdown(f"**{card.get('icon', '•')} {card.get('title', '')}**")

                    if card.get("help"):

                        with head_cols[1].popover("❓"):

                            st.markdown(f"**💡 {card.get('title', '도움말')}**")

                            cur_val = str(card.get("value", "")).strip()

                            if cur_val:

                                st.caption(f"현재 값: {cur_val}")

                            st.markdown(str(card.get("help")), unsafe_allow_html=True)

                    value = str(card.get("value", ""))

                    st.subheader(value)

                    if card.get("caption"):

                        st.markdown(f"<span style='font-size:0.82rem;color:{P['txt2']}'>{str(card.get('caption'))}</span>", unsafe_allow_html=True)

                    if card.get("status") == "good":

                        msg = str(card.get("message", ""))
                        if msg:
                            st.markdown(f"<div style='background:rgba(0,212,168,0.18);border:1px solid rgba(0,212,168,0.35);border-radius:8px;padding:0.3rem 0.55rem;color:#00d4a8;font-size:0.8rem;font-weight:700'>{msg}</div>", unsafe_allow_html=True)

                    elif card.get("status") == "warn":

                        msg = str(card.get("message", ""))
                        if msg:
                            st.markdown(f"<div style='background:rgba(255,209,102,0.18);border:1px solid rgba(255,209,102,0.35);border-radius:8px;padding:0.3rem 0.55rem;color:#ffd166;font-size:0.8rem;font-weight:700'>{msg}</div>", unsafe_allow_html=True)

                    elif card.get("status") == "bad":

                        msg = str(card.get("message", ""))
                        if msg:
                            st.markdown(f"<div style='background:rgba(255,77,109,0.18);border:1px solid rgba(255,77,109,0.35);border-radius:8px;padding:0.3rem 0.55rem;color:#ff4d6d;font-size:0.8rem;font-weight:700'>{msg}</div>", unsafe_allow_html=True)

                    elif card.get("message"):

                        msg = str(card.get("message"))
                        if msg:
                            st.markdown(f"<div style='background:rgba(99,179,237,0.12);border:1px solid rgba(99,179,237,0.25);border-radius:8px;padding:0.3rem 0.55rem;color:#63b3ed;font-size:0.8rem;font-weight:700'>{msg}</div>", unsafe_allow_html=True)

def select_focus_fib_level(level_table: pd.DataFrame, current_price: float) -> Dict:

    if level_table is None or level_table.empty:

        return {}

    core = level_table[level_table["비율"].isin(["0.382", "0.500", "0.618"])].copy()

    if core.empty:

        core = level_table.copy()

    core["dist"] = (core["가격"].astype(float) - float(current_price)).abs() / (float(current_price) + 1e-9)

    core["focus_score"] = core["강도 점수"].astype(float) * 0.6 + core["반응 횟수"].astype(float) * 8 - core["dist"] * 1000

    row = core.sort_values(["focus_score", "강도 점수", "반응 횟수"], ascending=False).iloc[0]

    return {

        "ratio": str(row["비율"]),

        "price": float(row["가격"]),

        "role": str(row["역할"]),

        "touches": int(row["반응 횟수"]),

        "strength": float(row["강도 점수"]),

        "comment": str(row["해석"]),

    }

def build_today_briefing(display_name: str, regime: Dict, trend_ctx: Dict, trade_plan: Dict, fib_template: Dict, focus_fib: Dict, flow_bias: str, flow_has_data: bool) -> str:

    parts = [

        f"{display_name}는 현재 {regime['regime']} 구간",

        f"차트 구조는 {trend_ctx['structure']}",

        f"실전 시그널은 {trade_plan['signal_grade']}등급({trade_plan['action']})",

    ]

    if focus_fib:

        parts.append(f"지금 가장 중요한 피보 레벨은 {focus_fib['ratio']}({focus_fib['price']:,.0f})")

    parts.append(f"자동 템플릿은 {fib_template['name']}")

    if flow_has_data:

        parts.append(f"최근 수급은 {flow_bias}")

    return " · ".join(parts) + "."

def assess_portfolio_position(name: str, qty: int, avg: float, cur: float) -> Dict:

    pnl_pct = (cur / avg - 1) * 100 if avg > 0 else 0.0

    pnl_amt = (cur - avg) * qty

    if pnl_pct >= 15:

        grade, action = "A", "수익구간 확대. 일부 익절 후 추세 보유 검토"

        status = "good"

    elif pnl_pct >= 5:

        grade, action = "B", "양호한 수익구간. 손절 상향하며 보유"

        status = "good"

    elif pnl_pct > -5:

        grade, action = "C", "중립 구간. 방향 확정 전 비중 유지"

        status = "warn"

    elif pnl_pct > -12:

        grade, action = "D", "손실 관리 구간. 지지 확인 전 추가매수 신중"

        status = "warn"

    else:

        grade, action = "E", "대손실 구간. 방어·손절 우선 검토"

        status = "bad"

    return {

        "종목": name,

        "수량": qty,

        "평단": avg,

        "현재가": cur,

        "평가손익": pnl_amt,

        "수익률": pnl_pct,

        "등급": grade,

        "액션": action,

        "status": status,

    }

def detect_flow_divergence(ind: Dict) -> Dict:

    has_data = float(ind["foreign_net"].abs().sum() + ind["institution_net"].abs().sum()) > 0

    if not has_data or len(ind["close"]) < 20:

        return {"available": False, "type": "none", "message": "수급 divergence를 계산할 데이터가 부족합니다.", "severity": "info"}

    price = ind["close"].astype(float)

    p20 = float(price.pct_change(20).iloc[-1])
    p20_100 = p20 * 100

    smart_flow20 = float((ind["foreign_net"] + ind["institution_net"]).tail(20).sum())

    smart_flow5 = float((ind["foreign_net"] + ind["institution_net"]).tail(5).sum())

    if p20 >= 0.05 and smart_flow20 < 0:

        return {"available": True, "type": "bearish", "severity": "warn", "message": "가격은 최근 20봉 기준 상승했지만 외국인·기관 합산 수급은 순유출입니다. 가격 상승 대비 수급 약화(bearish divergence) 가능성을 의심할 수 있습니다.", "caption": f"가격 {p20_100:+.2f}% / 스마트수급 {abbreviate_num(smart_flow20)}"}

    if p20 <= -0.05 and smart_flow20 > 0:

        return {"available": True, "type": "bullish", "severity": "ok", "message": "가격은 최근 20봉 기준 약세지만 외국인·기관 합산 수급은 순유입입니다. 가격 하락 대비 수급 개선(bullish divergence) 가능성을 볼 수 있습니다.", "caption": f"가격 {p20_100:+.2f}% / 스마트수급 {abbreviate_num(smart_flow20)}"}

    if smart_flow5 > 0 and smart_flow20 <= 0:

        return {"available": True, "type": "turning_positive", "severity": "info", "message": "장기 수급은 약했지만 최근 5봉 기준 외국인·기관 수급이 개선되고 있습니다. 초기 수급 반전 가능성 체크 구간입니다.", "caption": f"최근5봉 {abbreviate_num(smart_flow5)} / 최근20봉 {abbreviate_num(smart_flow20)}"}

    return {"available": True, "type": "none", "severity": "info", "message": "가격과 외국인·기관 수급 사이에 뚜렷한 divergence는 약한 편입니다.", "caption": f"가격 {p20_100:+.2f}% / 스마트수급 {abbreviate_num(smart_flow20)}"}

def build_rebalance_suggestions(assessed_rows: List[Dict], total_val: float) -> Dict:

    if not assessed_rows or total_val <= 0:

        return {"cards": [], "rows": pd.DataFrame(), "summary": []}

    rows = []

    for r in assessed_rows:

        value = float(r["현재가"]) * int(r["수량"])

        weight = value / (total_val + 1e-9) * 100

        suggestion = "유지"

        if weight >= 40:

            suggestion = "과대비중 경고: 일부 비중 축소 검토"

        if r["등급"] in ["D", "E"] and weight >= 15:

            suggestion = "손실 확대 + 비중 큼: 축소/손절 우선 검토"

        elif r["등급"] in ["A", "B"] and weight >= 25:

            suggestion = "수익 구간 + 비중 큼: 일부 익절 후 분산 검토"

        elif r["등급"] in ["A", "B"] and weight < 10:

            suggestion = "우량 성과 대비 비중 낮음: 재배분 후보"

        rows.append({**r, "비중(%)": weight, "리밸런싱 제안": suggestion})

    df = pd.DataFrame(rows).sort_values(["등급", "비중(%)"], ascending=[True, False]).reset_index(drop=True)

    overweight = df[df["비중(%)"] >= 35]

    risk_positions = df[df["등급"].isin(["D", "E"])]

    winners = df[df["등급"].isin(["A", "B"])]

    cards = [

        {"icon": "⚖️", "title": "과대 비중 종목 수", "value": str(len(overweight)), "caption": "35% 이상 비중 기준", "help": "한 종목 쏠림이 심하면 계좌 변동성이 커질 수 있습니다.", "message": "과대 비중 종목은 일부 익절/축소 후 분산을 검토하는 것이 좋습니다.", "status": "warn" if len(overweight) > 0 else "good"},

        {"icon": "🛑", "title": "방어 우선 종목 수", "value": str(len(risk_positions)), "caption": "D/E 등급 기준", "help": "손실 관리가 우선되는 종목 수입니다.", "message": "등급이 낮고 비중이 큰 종목부터 먼저 점검하세요.", "status": "bad" if len(risk_positions) > 0 else "good"},

        {"icon": "🔄", "title": "재배분 후보 수", "value": str(len(winners)), "caption": "A/B 등급 기준", "help": "성과가 양호해 추가 비중 배분을 고려할 수 있는 종목 수입니다.", "message": "수익과 추세가 좋은 종목은 재배분 후보가 될 수 있습니다.", "status": "good" if len(winners) > 0 else "info"},

    ]

    summary = []

    if len(overweight) > 0:

        summary.append(f"과대비중 종목: {', '.join(overweight['종목'].astype(str).head(3))}")

    if len(risk_positions) > 0:

        summary.append(f"방어 우선 종목: {', '.join(risk_positions['종목'].astype(str).head(3))}")

    if len(winners) > 0:

        summary.append(f"재배분 후보 종목: {', '.join(winners['종목'].astype(str).head(3))}")

    return {"cards": cards, "rows": df, "summary": summary}

def build_institutional_memo(display_name: str, regime: Dict, trend_ctx: Dict, trade_plan: Dict, scenario: Dict, focus_fib: Dict, flow_div: Dict) -> Dict:

    investment_points = [

        f"현재 레짐은 {regime['regime']}이며 추세 구조는 {trend_ctx['structure']}입니다.",

        f"실전 시그널은 {trade_plan['signal_grade']}등급으로, 핵심 지지 {fmt_price(trade_plan['support1'])} / 저항 {fmt_price(trade_plan['resist1'])}이 분기점입니다.",

    ]

    if focus_fib:

        investment_points.append(f"현재 최중요 피보 레벨은 {focus_fib.get('ratio')} ({fmt_price(focus_fib.get('price', np.nan))})이며, {focus_fib.get('comment','')}.")

    if flow_div.get("available"):

        investment_points.append(flow_div.get("message", ""))

    risks = [

        f"손절 기준은 {fmt_price(trade_plan['stop'])}이며 이탈 시 기존 시나리오가 훼손될 수 있습니다.",

        f"하락 시나리오 확률은 {scenario['bear_prob']:.0f}%로, 지지 붕괴 시 변동성 확대를 감안해야 합니다.",

    ]

    if trend_ctx['rsi_state'] == '과열권':

        risks.append("RSI 과열 상태이므로 상단 비율대에서는 추격매수보다 분할익절/눌림대기가 유리할 수 있습니다.")

    elif trend_ctx['rsi_state'] == '과매도권':

        risks.append("과매도 상태라도 지지 확인 전 성급한 진입은 반등 실패 리스크가 있습니다.")

    checklist = [

        f"현재가가 {fmt_price(trade_plan['resist1'])} 상단에서 종가 안착하는지 확인",

        "거래량이 20봉 평균 대비 유지/증가하는지 확인",

        "외국인·기관 수급이 가격 방향과 동조하는지 확인",

        f"핵심 피보 레벨 {focus_fib.get('ratio','N/A')}의 지지/저항 반응 확인" if focus_fib else "핵심 피보 레벨 반응 확인",

    ]

    conclusion = "긍정적이나 확인 필요" if trade_plan['signal_grade'] in ['A', 'B'] else "중립적 접근 권고" if trade_plan['signal_grade'] == 'C' else "보수적 접근 권고"

    return {"investment_points": investment_points, "risks": risks, "checklist": checklist, "conclusion": conclusion}

def build_investment_rating(final_score: float, trade_plan: Dict, scenario: Dict, flow_div: Dict) -> Dict:

    bull = float(scenario.get('bull_prob', 33))

    bear = float(scenario.get('bear_prob', 33))

    signal = str(trade_plan.get('signal_grade', 'C'))

    divergence = str(flow_div.get('type', 'none'))

    if final_score >= 78 and signal in ['A', 'B'] and bull >= bear + 10 and divergence != 'bearish':

        grade, eng, desc = '강력매수', 'Strong Buy', '추세, 시나리오, 수급이 동시에 우호적입니다.'

    elif final_score >= 68 and signal in ['A', 'B'] and divergence != 'bearish':

        grade, eng, desc = '매수', 'Buy', '구조는 양호하나 추격보다는 눌림/확인 후 접근이 유리합니다.'

    elif final_score >= 55 and signal in ['B', 'C']:

        grade, eng, desc = '중립', 'Neutral', '방향성은 있으나 확인 신호가 더 필요합니다.'

    elif final_score >= 45:

        grade, eng, desc = '비중축소', 'Reduce', '구조는 불안정하며 비중 관리가 우선입니다.'

    else:

        grade, eng, desc = '매도우위', 'Sell', '방어 우선 구간입니다. 지지 붕괴 시 리스크 관리가 필요합니다.'

    return {"grade": grade, "eng": eng, "desc": desc}

def refine_pattern_result(pattern_result: Dict, ind: Dict, current_price: float) -> Dict:

    if not pattern_result or not pattern_result.get('patterns'):

        return pattern_result

    ma20 = float(ind['ma20'].iloc[-1])

    ma60 = float(ind['ma60'].iloc[-1])

    macd = float(ind['macd'].iloc[-1])

    signal = float(ind['signal'].iloc[-1])

    vol_spike = float(ind['vol_ratio'].iloc[-1])

    close_above_ma = current_price > ma20 > ma60

    close_below_ma = current_price < ma20 < ma60

    for p in pattern_result['patterns']:

        conf = float(p.get('confidence', 60.0))

        direction = p.get('direction', '중립')

        breakout = p.get('breakout')

        invalid = p.get('invalidation')

        if direction == '상승':

            if close_above_ma: conf += 4

            if macd > signal: conf += 3

            if vol_spike > 1.2: conf += 2

            if breakout is not None and current_price >= float(breakout): conf += 5

            if invalid is not None and current_price <= float(invalid): conf -= 8

        elif direction == '하락':

            if close_below_ma: conf += 4

            if macd < signal: conf += 3

            if vol_spike > 1.2: conf += 2

            if breakout is not None and current_price <= float(breakout): conf += 5

            if invalid is not None and current_price >= float(invalid): conf -= 8

        else:

            conf += 1 if vol_spike > 1.1 else 0

        p['confidence'] = float(np.clip(conf, 20, 95))

        p['comment'] = p.get('comment', p.get('summary', ''))

        p['strategy'] = _pattern_strategy(p)

    pattern_result['patterns'] = sorted(

        pattern_result['patterns'],

        key=lambda x: (PATTERN_STAGE_RANK.get(x.get('stage', x.get('status', '관찰')), 9), -float(x.get('freshness', 0)), -float(x.get('confidence', 0))),

    )

    pattern_result['best'] = pattern_result['patterns'][0] if pattern_result['patterns'] else None

    return pattern_result

def compute_confluence_score(ind: Dict, regime: Dict, trade_plan: Dict, focus_fib: Dict, flow_div: Dict, best_pattern: Optional[Dict], factors: Dict) -> Dict:

    score = 50.0

    reasons = []

    if float(ind['close'].iloc[-1]) > float(ind['ma20'].iloc[-1]):

        score += 6; reasons.append('현재가가 MA20 위')

    if float(ind['ma20'].iloc[-1]) > float(ind['ma60'].iloc[-1]):

        score += 6; reasons.append('MA20 > MA60')

    if factors['macd'] > factors['signal']:

        score += 5; reasons.append('MACD 상방 우위')

    if factors['vol_spike'] > 1.2:

        score += 4; reasons.append('거래량 증가')

    if regime['trend_score'] >= 4:

        score += 6; reasons.append('추세점수 우수')

    if focus_fib:

        if str(focus_fib.get('ratio')) in ['0.618', '0.500', '0.382']:

            score += 5; reasons.append(f"핵심 Fib {focus_fib.get('ratio')} 반응권")

        if float(focus_fib.get('strength', 0)) >= 60:

            score += 5; reasons.append('피보 강도 높음')

    if best_pattern:

        _fresh_w = float(best_pattern.get('freshness', 100)) / 100.0

        _stage = best_pattern.get('stage', best_pattern.get('status', '관찰'))

        if _stage in ('소진', '만료'):

            _fresh_w *= 0.3

        score += min(float(best_pattern.get('confidence', 0)) * 0.12, 10) * _fresh_w

        reasons.append(f"대표 패턴 {best_pattern.get('name')}({_stage})")

        if best_pattern.get('direction') == '상승':

            score += 4 * _fresh_w

        elif best_pattern.get('direction') == '하락':

            score -= 4 * _fresh_w

    if flow_div.get('type') == 'bullish':

        score += 7; reasons.append('수급 Bullish divergence')

    elif flow_div.get('type') == 'bearish':

        score -= 8; reasons.append('수급 Bearish divergence')

    score = float(np.clip(score, 0, 100))

    label = '매우 강함' if score >= 80 else '양호' if score >= 65 else '보통' if score >= 50 else '주의'

    return {'score': score, 'label': label, 'reasons': reasons[:5]}

def build_analysis_exports(display_name: str, asof: str, investment_rating: Dict, regime: Dict, trend_ctx: Dict, trade_plan: Dict, scenario: Dict, focus_fib: Dict, flow_div: Dict, best_pattern: Optional[Dict], commentary_sections: List[Dict], unit: str, confluence_score: Dict) -> Dict:

    lines: List[str] = []

    lines.append(f"[종목] {display_name}")

    lines.append(f"[기준일] {asof}")

    lines.append(f"[투자등급] {investment_rating['grade']} ({investment_rating['eng']}) - {investment_rating['desc']}")

    lines.append(f"[레짐] {regime['regime']} / 추세구조 {trend_ctx['structure']}")

    lines.append(f"[실전시그널] {trade_plan['signal_grade']}등급 / {trade_plan['action']}")

    lines.append(f"[지지/저항] {fmt_price(trade_plan['support1'])}{unit} / {fmt_price(trade_plan['resist1'])}{unit}")

    lines.append(f"[손절/목표] 손절 {fmt_price(trade_plan['stop'])}{unit} / 1차 {fmt_price(trade_plan['target1'])}{unit} / 2차 {fmt_price(trade_plan['target2'])}{unit} / 3차 {fmt_price(trade_plan['target3'])}{unit}")

    lines.append(f"[시나리오] 상승 {scenario['bull_prob']:.0f}% / 횡보 {scenario['base_prob']:.0f}% / 하락 {scenario['bear_prob']:.0f}%")

    if focus_fib:

        lines.append(f"[핵심 피보] Fib {focus_fib.get('ratio')} / {fmt_price(focus_fib.get('price', np.nan))}{unit} / {focus_fib.get('comment','')}")

    if best_pattern:

        lines.append(f"[대표 패턴] {best_pattern.get('name')} / 방향 {best_pattern.get('direction')} / 단계 {best_pattern.get('stage', best_pattern.get('status'))} / 완성 후 {best_pattern.get('bars_since_end', '?')}봉 경과 / 신뢰도 {best_pattern.get('confidence',0):.1f}")

    if flow_div.get("available"):

        lines.append(f"[수급 Divergence] {flow_div.get('message','')}")

    lines.append(f"[컨플루언스 점수] {confluence_score['score']:.1f} / {confluence_score['label']} / {', '.join(confluence_score['reasons'])}")

    lines.append("")

    lines.append("[상세 리포트]")

    for sec in commentary_sections:

        lines.append(f"- {sec['title']}")

        lines.append(htmlish_to_markdown(sec['body']))

        lines.append("")

    text_out = "\n".join(lines)

    html_out = f"<html><head><meta charset='utf-8'><title>{html.escape(display_name)} 분석 리포트</title></head><body>"

    html_out += f"<h1>{html.escape(display_name)} 분석 리포트</h1>"

    html_out += f"<p>기준일: {html.escape(asof)}</p>"

    html_out += "<h2>요약</h2><pre style='white-space:pre-wrap;font-family:Arial,sans-serif;'>" + html.escape(text_out) + "</pre>"

    html_out += "</body></html>"

    return {"txt": text_out, "html": html_out}

def detect_chart_events(df: pd.DataFrame, ind: Dict, main_fib: Optional[Dict] = None, touch_map: Optional[Dict] = None) -> List[Dict]:

    events: List[Dict] = []

    if df.empty:

        return events

    look = df.tail(min(140, len(df))).copy()

    close = ind['close'].reindex(look.index).astype(float)

    vol_ratio = ind['vol_ratio'].reindex(look.index).astype(float)

    atr = ind['atr'].reindex(look.index).astype(float)

    ret5 = close.pct_change(5).fillna(0)

    # 급등 시작점

    surge_score = ret5.clip(lower=0) * 100 + vol_ratio.fillna(0) * 3

    surge_candidates = surge_score[(ret5 > 0.06) & (close > ind['ma20'].reindex(look.index))]

    if not surge_candidates.empty:

        dt = surge_candidates.idxmax()

        events.append({"date": dt, "price": float(close.loc[dt]), "label": '급등 시작점', "icon": '🚀', "color": '#ffd166', "kind": 'surge'})

    # 거래량 폭발점

    if not vol_ratio.dropna().empty and float(vol_ratio.max()) >= 1.8:

        dt = vol_ratio.idxmax()

        events.append({"date": dt, "price": float(close.loc[dt]), "label": '거래량 폭발점', "icon": '💥', "color": '#22d3ee', "kind": 'volume'})

    # 수급 반전점

    has_flow = float(ind['foreign_net'].abs().sum() + ind['institution_net'].abs().sum()) > 0

    if has_flow:

        smart = (ind['foreign_net'] + ind['institution_net']).reindex(look.index).astype(float)

        flow5 = smart.rolling(5, min_periods=1).sum()

        cross_up = (flow5 > 0) & (flow5.shift(1) <= 0)

        cross_dn = (flow5 < 0) & (flow5.shift(1) >= 0)

        if cross_up.any():

            dt = flow5[cross_up].index[-1]

            events.append({"date": dt, "price": float(close.loc[dt]), "label": '수급 반전점(+)', "icon": '🟢', "color": '#00d4a8', "kind": 'flow'})

        elif cross_dn.any():

            dt = flow5[cross_dn].index[-1]

            events.append({"date": dt, "price": float(close.loc[dt]), "label": '수급 반전점(-)', "icon": '🔴', "color": '#ff4d6d', "kind": 'flow'})

    # 피보 반응 성공/실패점

    if main_fib is not None and touch_map:

        cp = float(ind['close'].iloc[-1])

        for ratio in [0.618, 0.5, 0.382]:

            touches = touch_map.get(ratio, [])

            if not touches:

                continue

            dt = touches[-1]

            level = float(main_fib['levels'][ratio])

            if cp >= level * 1.01:

                label = f'Fib {ratio:.3f} 반응 성공'

                color = '#00d4a8'

            elif cp <= level * 0.99:

                label = f'Fib {ratio:.3f} 이탈 실패'

                color = '#ff4d6d'

            else:

                label = f'Fib {ratio:.3f} 분기'

                color = '#ffd166'

            events.append({"date": pd.Timestamp(dt), "price": level, "label": label, "icon": '🧬', "color": color, "kind": 'fib'})

            break

    uniq = []

    seen = set()

    for e in events:

        key = (str(e['date']), e['label'])

        if key not in seen:

            uniq.append(e)

            seen.add(key)

    return uniq[:4]

def run_strategy_backtest(df: pd.DataFrame, ind: Dict, main_fib: Optional[Dict] = None) -> Dict:

    close = ind['close'].astype(float)

    ma20 = ind['ma20'].astype(float)

    ma60 = ind['ma60'].astype(float)

    macd = ind['macd'].astype(float)

    sig = ind['signal'].astype(float)

    vol_ratio = ind['vol_ratio'].astype(float)

    fib_entry = float(main_fib['levels'].get(0.5, close.median())) if main_fib else float(close.median())

    fib_exit = float(main_fib['levels'].get(0.382, close.median())) if main_fib else float(close.median())

    entry_cond = (close > ma20) & (ma20 > ma60) & (macd > sig) & (vol_ratio > 0.95) & (close > fib_entry)

    exit_cond = (close < ma20) | (macd < sig) | (close < fib_exit)

    pos = pd.Series(0.0, index=close.index)

    in_pos = False

    entry_price = 0.0

    trade_rets = []

    trade_dates = []

    entry_dt = None

    for i in range(1, len(close)):

        if not in_pos and bool(entry_cond.iloc[i - 1]):

            in_pos = True

            entry_price = float(close.iloc[i])

            entry_dt = close.index[i]

            pos.iloc[i] = 1.0

        elif in_pos:

            pos.iloc[i] = 1.0

            if bool(exit_cond.iloc[i - 1]):

                exit_price = float(close.iloc[i])

                trade_rets.append(exit_price / (entry_price + 1e-9) - 1)

                trade_dates.append((entry_dt, close.index[i]))

                in_pos = False

                pos.iloc[i] = 0.0

                entry_dt = None

    if in_pos and entry_dt is not None:

        exit_price = float(close.iloc[-1])

        trade_rets.append(exit_price / (entry_price + 1e-9) - 1)

        trade_dates.append((entry_dt, close.index[-1]))

    rets = close.pct_change().fillna(0)

    strat = pos.shift(1).fillna(0) * rets

    equity = (1 + strat).cumprod()

    bh = (1 + rets).cumprod()

    dd = equity / equity.cummax() - 1

    n = max(len(close), 1)

    ar = float(max(equity.iloc[-1], 1e-9) ** (252 / n) - 1)

    vol = float(strat.std() * np.sqrt(252)) if len(strat) > 1 else 0.0

    sharpe = ar / (vol + 1e-9)

    win_rate = float((np.array(trade_rets) > 0).mean() * 100) if trade_rets else 0.0

    return {

        'equity': equity,

        'buyhold': bh,

        'strategy_return': float(equity.iloc[-1] - 1),

        'buyhold_return': float(bh.iloc[-1] - 1),

        'max_dd': float(dd.min()),

        'trades': int(len(trade_rets)),

        'win_rate': win_rate,

        'sharpe': float(sharpe),

        'trade_rets': trade_rets,

        'trade_dates': trade_dates,

    }

def score_symbol_scanner(row: pd.Series, sd, ed) -> Optional[Dict]:

    if not FDR_AVAILABLE:

        return None

    code = str(row.get('Code', '')).zfill(6)

    name = str(row.get('Name', code))

    market = str(row.get('Market', ''))

    try:

        raw = fdr.DataReader(code, start=sd, end=ed)

        raw = normalize_price_cols(raw)

        if raw.empty or len(raw) < 80:

            return None

        ind = compute_indicators(raw)

        reg = market_regime(ind)

        fac = factor_scores(ind)

        swing = find_krx_swing(raw, lookback=min(260, len(raw)), mode='dominant', is_kr=True)

        fib = build_fib_package(swing) if swing is not None else None

        fib_score = 50.0

        focus_ratio = '-'

        focus_price = np.nan

        if fib is not None:

            fib_score = fib_position_score((float(ind['close'].iloc[-1]) - fib['low']) / (fib['range'] + 1e-9))

            lvl, _, _ = build_level_table(raw, ind, fib, None, float(ind['close'].iloc[-1]))

            focus = select_focus_fib_level(lvl, float(ind['close'].iloc[-1]))

            if focus:

                focus_ratio = focus.get('ratio', '-')

                focus_price = float(focus.get('price', np.nan))

        total = round(fac['total'] * 0.50 + fib_score * 0.20 + reg['trend_score'] * 6 + (8 if fac['vol_spike'] > 1.2 else 0), 1)

        return {

            '종목명': name,

            '코드': code,

            '시장': market,

            '종합점수': total,

            '레짐': reg['regime'],

            'RSI': round(fac['rsi'], 1),

            '거래량배율': round(fac['vol_spike'], 2),

            '피보점수': round(fib_score, 1),

            '핵심비율': focus_ratio,

            '핵심가격': round(focus_price, 0) if np.isfinite(focus_price) else np.nan,

        }

    except Exception:

        return None

def _pct_similarity(a: float, b: float) -> float:

    return abs(float(a) - float(b)) / ((abs(float(a)) + abs(float(b))) / 2 + 1e-9)

def _fit_line_from_pivots(points: List[Dict]) -> Optional[Tuple[float, float]]:

    if len(points) < 2:

        return None

    xs = np.array([float(p['idx']) for p in points], dtype=float)

    ys = np.array([float(p['price']) for p in points], dtype=float)

    m, b = np.polyfit(xs, ys, 1)

    return float(m), float(b)

def _line_y(line: Tuple[float, float], x: float) -> float:

    return float(line[0] * x + line[1])

def _pattern_status(direction: str, current_price: float, breakout: Optional[float], invalidation: Optional[float]) -> str:

    if breakout is None:

        return '관찰'

    if direction == '상승':

        return '활성' if current_price >= breakout else '대기'

    if direction == '하락':

        return '활성' if current_price <= breakout else '대기'

    return '관찰'

# 패턴 단계(stage) 우선순위

PATTERN_STAGE_RANK = {'돌파 확인': 0, '형성중': 1, '돌파 진행': 2, '대기': 3, '관찰': 4, '활성': 2, '상방돌파': 0, '하방이탈': 0, '소진': 8, '만료': 9}

def _detect_breakout_info(sub: pd.DataFrame, direction: str, breakout: Optional[float], end_idx: int) -> Optional[Dict]:

    """패턴 완성(마지막 피벗) 이후 첫 종가 돌파 봉을 찾고, 거래량을 기록합니다."""

    if breakout is None or len(sub) == 0:

        return None

    closes = sub['Close'].astype(float).values

    vols = sub['Volume'].astype(float).fillna(0).values

    vol20 = sub['Volume'].astype(float).fillna(0).rolling(20, min_periods=1).mean().values

    n = len(sub)

    for i in range(max(end_idx + 1, 1), n):

        if direction == '상승' or direction == '중립':

            crossed = closes[i] >= float(breakout)

        else:

            crossed = closes[i] <= float(breakout)

        if crossed:

            vr = float(vols[i] / (vol20[i] + 1e-9))

            return {

                'idx': int(i),

                'date': sub.index[i],

                'bars_ago': int(n - 1 - i),

                'vol_ratio': vr,

                'vol_confirmed': vr >= 1.25,

            }

    return None

def _apply_pattern_freshness(patterns: List[Dict], sub: pd.DataFrame, max_age: int = 30, include_expired: bool = False) -> List[Dict]:

    """패턴 최신성 엔진."""

    n = len(sub)

    cp = float(sub['Close'].iloc[-1])

    out: List[Dict] = []

    for p in patterns:

        pts = p.get('points') or []

        if pts:

            end_idx = max(int(x['idx']) for x in pts)

            start_idx = min(int(x['idx']) for x in pts)

        else:

            end_idx = n - 1

            start_idx = max(0, n - 35)

        bars_since = (n - 1) - end_idx

        freshness = float(max(0.0, 1.0 - bars_since / max(max_age, 1)) * 100)

        p['start_idx'] = start_idx

        p['end_idx'] = end_idx

        p['start_date'] = sub.index[start_idx]

        p['end_date'] = sub.index[end_idx]

        p['duration_bars'] = int(end_idx - start_idx)

        p['bars_since_end'] = int(bars_since)

        p['freshness'] = round(freshness, 1)

        direction = p.get('direction', '중립')

        breakout = p.get('breakout')

        bo = _detect_breakout_info(sub, direction, breakout, end_idx)

        p['breakout_info'] = bo

        # 측정 목표(measure rule) 기반 소진 판정

        height = None

        if breakout is not None and p.get('target') is not None:

            height = abs(float(p['target']) - float(breakout))

        exhausted = False

        if bo is not None and height is not None and height > 0:

            travel = (cp - float(breakout)) if direction == '상승' else (float(breakout) - cp) if direction == '하락' else abs(cp - float(breakout))

            if travel >= height * 0.95:

                exhausted = True

        # 단계(stage) 판정

        if bars_since > max_age:

            stage = '만료'

        elif exhausted:

            stage = '소진'

        elif bo is not None and bo['bars_ago'] <= 5:

            stage = '돌파 확인'

        elif bo is not None:

            stage = '돌파 진행'

        elif bars_since <= max(3, max_age // 4):

            stage = '형성중'

        else:

            stage = '대기'

        p['stage'] = stage

        p['status'] = stage

        p['vol_confirmed'] = bool(bo and bo.get('vol_confirmed'))

        # 신선도·거래량·단계를 신뢰도에 반영

        conf = float(p.get('confidence', 60.0))

        conf *= (0.55 + 0.45 * freshness / 100.0)

        if p['vol_confirmed']:

            conf += 5

        if stage == '돌파 확인':

            conf += 4

        elif stage in ('소진', '만료'):

            conf *= 0.6

        p['confidence'] = float(np.clip(conf, 20, 95))

        if stage in ('소진', '만료') and not include_expired:

            continue

        out.append(p)

    out.sort(key=lambda x: (PATTERN_STAGE_RANK.get(x.get('stage', '관찰'), 9), -float(x.get('freshness', 0)), -float(x.get('confidence', 0))))

    return out

def _pattern_strategy(pattern: Dict, unit: str = '') -> List[str]:

    """단계(stage)·신선도·돌파거래량까지 반영한 실전형 해설 생성."""

    direction = pattern.get('direction', '중립')

    breakout = pattern.get('breakout')

    invalid = pattern.get('invalidation')

    target = pattern.get('target')

    stage = pattern.get('stage', pattern.get('status', '관찰'))

    bars_since = pattern.get('bars_since_end')

    freshness = pattern.get('freshness')

    bo = pattern.get('breakout_info')

    lines: List[str] = []

    age_txt = f"패턴 완성 후 {bars_since}봉 경과" if bars_since is not None else ""

    fresh_txt = f"신선도 {freshness:.0f}점" if freshness is not None else ""

    meta = " · ".join(t for t in [age_txt, fresh_txt] if t)

    stage_msg = {

        '형성중': f"지금 우측이 만들어지고 있는 현재진행형 패턴입니다 ({meta}). 완성 여부와 넥라인 돌파를 같이 추적하세요.",

        '돌파 확인': f"최근 5봉 이내에 종가 기준 돌파가 확인된 가장 거래 가치가 높은 단계입니다 ({meta}).",

        '돌파 진행': f"돌파 이후 추세가 진행 중입니다 ({meta}). 신규 진입은 되돌림(풀백) 재확인 후가 유리합니다.",

        '대기': f"패턴 형태는 완성됐지만 아직 종가 돌파 확인 전입니다 ({meta}). 돌파 전 진입은 통계적으로 실패율이 크게 높습니다.",

        '관찰': f"아직 거래 신호 단계가 아닙니다 ({meta}).",

        '소진': f"돌파 후 측정 목표(패턴 높이)를 대부분 달성한 소진 단계입니다 ({meta}). 신규 진입 근거로 쓰기엔 늦었습니다.",

        '만료': f"패턴 완성 후 시간이 너무 많이 지나 실전 유효성이 사라진 만료 패턴입니다 ({meta}).",

    }.get(stage, f"현재 패턴 상태: {stage}. ({meta})")

    lines.append(f"[{stage}] {stage_msg}")

    lines.append(pattern.get('summary', ''))

    if bo is not None:

        vol_txt = f"돌파봉 거래량은 20봉 평균 대비 {bo['vol_ratio']:.2f}배"

        if bo.get('vol_confirmed'):

            lines.append(f"✅ {vol_txt}로 거래량 확인 기준(1.25배 이상)을 충족했습니다. 돌파의 질이 양호합니다.")

        else:

            lines.append(f"⚠️ {vol_txt}로 거래량 확인이 부족합니다. 가짜 돌파(휩쏘) 가능성을 열어두고 되돌림을 기다리는 것이 안전합니다.")

    if direction == '상승':

        lines.append(f"돌파 기준: {fmt_price(breakout)}{unit} 상단 종가 안착과 거래량 증가를 함께 확인하세요." if breakout else "상단 추세선 돌파 여부를 확인하세요.")

        lines.append(f"무효화 기준: {fmt_price(invalid)}{unit} 하회 시 패턴 실패 가능성이 커집니다." if invalid else "하단 지지 이탈 시 패턴 실패 가능성을 체크하세요.")

        lines.append(f"목표 영역: {fmt_price(target)}{unit} 전후를 1차 목표로 참고하세요. (패턴 높이를 돌파점에 더한 측정 목표)" if target else "돌파 후 직전 고점/확장레벨을 목표로 보세요.")

    elif direction == '하락':

        lines.append(f"이탈 기준: {fmt_price(breakout)}{unit} 하단 종가 이탈 시 하락 패턴 신뢰도가 올라갑니다." if breakout else "하단 추세선 이탈 여부를 확인하세요.")

        lines.append(f"무효화 기준: {fmt_price(invalid)}{unit} 회복 시 패턴 실패 가능성이 커집니다." if invalid else "상단 추세선 회복 시 패턴 실패 가능성을 체크하세요.")

        lines.append(f"하락 목표: {fmt_price(target)}{unit} 전후를 1차 목표로 참고하세요. (패턴 높이를 이탈점에서 뺀 측정 목표)" if target else "이탈 후 최근 저점/확장레벨을 목표로 보세요.")

    else:

        lines.append("중립 패턴은 방향 확정 전까지 상단 돌파 / 하단 이탈을 동시에 열어두고 봐야 합니다.")

        if breakout and invalid:

            lines.append(f"상단/하단 분기선: {fmt_price(breakout)}{unit} / {fmt_price(invalid)}{unit}.")

    return [x for x in lines if x]

def analyze_chart_patterns(df: pd.DataFrame, ind: Dict, is_kr: bool = False, lookback: int = 140, max_age: int = 30, include_expired: bool = False) -> Dict:

    """최신성 우선 패턴 탐지."""

    sub = df.tail(min(len(df), lookback)).copy()

    if len(sub) < 40:

        return {'patterns': [], 'best': None, 'pivots': [], 'sub': sub, 'max_age': max_age}

    pivots = build_pivot_candidates(sub, orders=(3, 5, 8))

    pivots = filter_pivots_for_krx(sub, pivots, is_kr=is_kr)

    for p in pivots:

        p['date'] = sub.index[p['idx']]

    cp = float(sub['Close'].iloc[-1])

    n_sub = len(sub)

    candidates: List[Dict] = []

    def _is_recent_pts(pts: List[Dict]) -> bool:

        if include_expired or not pts:

            return True

        last_idx = max(int(x['idx']) for x in pts)

        return (n_sub - 1 - last_idx) <= max_age * 2

    def add_pattern(p: Dict):

        if not p:

            return

        if not _is_recent_pts(p.get('points') or []):

            return

        if p.get('status') is None:

            p['status'] = _pattern_status(p.get('direction', '중립'), cp, p.get('breakout'), p.get('invalidation'))

        candidates.append(p)

    for i in range(max(0, len(pivots) - 8), len(pivots) - 2):

        seq3 = pivots[i:i + 3]

        if len(seq3) == 3:

            a, b, c = seq3

            if [a['type'], b['type'], c['type']] == ['H', 'L', 'H']:

                sim = _pct_similarity(a['price'], c['price'])

                neckline = float(b['price'])

                if sim <= 0.05 and min(a['price'], c['price']) > neckline * 1.04:

                    top = (a['price'] + c['price']) / 2

                    add_pattern({'name': '더블탑', 'direction': '하락', 'confidence': round(72 - sim * 200 + (8 if cp <= neckline else 0), 1), 'breakout': neckline, 'invalidation': max(a['price'], c['price']), 'target': neckline - (top - neckline), 'summary': '유사한 두 개의 고점 이후 넥라인 이탈 시 하락 전환으로 해석하는 대표 반전 패턴입니다.', 'points': [a, b, c]})

            if [a['type'], b['type'], c['type']] == ['L', 'H', 'L']:

                sim = _pct_similarity(a['price'], c['price'])

                neckline = float(b['price'])

                if sim <= 0.05 and neckline > max(a['price'], c['price']) * 1.04:

                    bot = (a['price'] + c['price']) / 2

                    add_pattern({'name': '더블바텀', 'direction': '상승', 'confidence': round(72 - sim * 200 + (8 if cp >= neckline else 0), 1), 'breakout': neckline, 'invalidation': min(a['price'], c['price']), 'target': neckline + (neckline - bot), 'summary': '유사한 두 개의 저점 이후 넥라인 돌파 시 상승 전환으로 해석하는 대표 반전 패턴입니다.', 'points': [a, b, c]})

    for i in range(max(0, len(pivots) - 10), len(pivots) - 4):

        seq5 = pivots[i:i + 5]

        if len(seq5) < 5:

            continue

        a, b, c, d, e = seq5

        types = [x['type'] for x in seq5]

        if types == ['H', 'L', 'H', 'L', 'H']:

            shoulders_sim = _pct_similarity(a['price'], e['price'])

            neckline = (b['price'] + d['price']) / 2

            if c['price'] > max(a['price'], e['price']) * 1.03 and shoulders_sim <= 0.06:

                add_pattern({'name': '헤드앤숄더', 'direction': '하락', 'confidence': round(78 - shoulders_sim * 180 + (8 if cp <= neckline else 0), 1), 'breakout': neckline, 'invalidation': c['price'], 'target': neckline - (c['price'] - neckline), 'summary': '가운데 머리가 가장 높고 양 어깨가 비슷한 높이일 때 나타나는 대표 하락 반전 패턴입니다.', 'points': seq5})

            highs = [a['price'], c['price'], e['price']]

            if max(highs) / (min(highs) + 1e-9) - 1 <= 0.06:

                add_pattern({'name': '트리플탑', 'direction': '하락', 'confidence': 74.0 + (6 if cp <= neckline else 0), 'breakout': neckline, 'invalidation': max(highs), 'target': neckline - ((sum(highs) / 3) - neckline), 'summary': '세 번의 고점 실패 후 넥라인 이탈 시 하락 전환으로 해석하는 패턴입니다.', 'points': seq5})

        if types == ['L', 'H', 'L', 'H', 'L']:

            shoulders_sim = _pct_similarity(a['price'], e['price'])

            neckline = (b['price'] + d['price']) / 2

            if c['price'] < min(a['price'], e['price']) * 0.97 and shoulders_sim <= 0.06:

                add_pattern({'name': '역헤드앤숄더', 'direction': '상승', 'confidence': round(78 - shoulders_sim * 180 + (8 if cp >= neckline else 0), 1), 'breakout': neckline, 'invalidation': c['price'], 'target': neckline + (neckline - c['price']), 'summary': '가운데 저점(머리)이 가장 낮고 양 어깨가 비슷할 때 나타나는 대표 상승 반전 패턴입니다.', 'points': seq5})

            lows = [a['price'], c['price'], e['price']]

            if max(lows) / (min(lows) + 1e-9) - 1 <= 0.06:

                add_pattern({'name': '트리플바텀', 'direction': '상승', 'confidence': 74.0 + (6 if cp >= neckline else 0), 'breakout': neckline, 'invalidation': min(lows), 'target': neckline + (neckline - (sum(lows) / 3)), 'summary': '세 번의 저점 지지 이후 넥라인 돌파 시 상승 전환으로 해석하는 패턴입니다.', 'points': seq5})

    recent = pivots[-8:]

    highs = [p for p in recent if p['type'] == 'H'][-3:]

    lows = [p for p in recent if p['type'] == 'L'][-3:]

    if len(highs) >= 2 and len(lows) >= 2:

        upper = _fit_line_from_pivots(highs)

        lower = _fit_line_from_pivots(lows)

        if upper and lower:

            sx_u = upper[0] / (cp + 1e-9)

            sx_l = lower[0] / (cp + 1e-9)

            x0 = float(min(highs[0]['idx'], lows[0]['idx']))

            x1 = float(max(highs[-1]['idx'], lows[-1]['idx']))

            width0 = _line_y(upper, x0) - _line_y(lower, x0)

            width1 = _line_y(upper, x1) - _line_y(lower, x1)

            narrowing = width1 < width0 * 0.92

            high_span = (max([p['price'] for p in highs]) - min([p['price'] for p in highs])) / (cp + 1e-9)

            low_span = (max([p['price'] for p in lows]) - min([p['price'] for p in lows])) / (cp + 1e-9)

            upper_now = _line_y(upper, float(len(sub) - 1))

            lower_now = _line_y(lower, float(len(sub) - 1))

            if high_span <= 0.03 and sx_l > 0 and narrowing:

                add_pattern({'name': '상승삼각형', 'direction': '상승', 'confidence': 78.0 + (6 if cp >= upper_now else 0), 'breakout': upper_now, 'invalidation': lower_now, 'target': upper_now + (width0 * 0.8), 'summary': '저항은 거의 수평이고 저점은 점점 높아지는 전형적인 상승 지속 패턴입니다.', 'points': recent, 'upper_line': upper, 'lower_line': lower})

            if low_span <= 0.03 and sx_u < 0 and narrowing:

                add_pattern({'name': '하락삼각형', 'direction': '하락', 'confidence': 78.0 + (6 if cp <= lower_now else 0), 'breakout': lower_now, 'invalidation': upper_now, 'target': lower_now - (width0 * 0.8), 'summary': '지지는 거의 수평이고 고점은 점점 낮아지는 전형적인 하락 지속 패턴입니다.', 'points': recent, 'upper_line': upper, 'lower_line': lower})

            if sx_u < 0 and sx_l > 0 and narrowing:

                status = '관찰'

                if cp >= upper_now:

                    status = '상방돌파'

                elif cp <= lower_now:

                    status = '하방이탈'

                add_pattern({'name': '대칭삼각형', 'direction': '중립', 'confidence': 73.0, 'breakout': upper_now, 'invalidation': lower_now, 'target': cp + np.sign(cp - upper_now) * (width0 * 0.8) if cp >= upper_now else cp - (width0 * 0.8), 'summary': '고점은 낮아지고 저점은 높아지며 수렴 후 방향이 결정되는 패턴입니다.', 'points': recent, 'upper_line': upper, 'lower_line': lower, 'status': status})

            if sx_u < 0 and sx_l < 0 and narrowing and abs(sx_u) > abs(sx_l) * 1.1:

                add_pattern({'name': '하락쐐기형', 'direction': '상승', 'confidence': 80.0 + (6 if cp >= upper_now else 0), 'breakout': upper_now, 'invalidation': lower_now, 'target': upper_now + width0, 'summary': '고점과 저점이 모두 낮아지지만 하단선보다 상단선이 더 가파르게 내려오며 수렴하는 상승 반전형 패턴입니다.', 'points': recent, 'upper_line': upper, 'lower_line': lower})

            if sx_u > 0 and sx_l > 0 and narrowing and abs(sx_l) > abs(sx_u) * 1.1:

                add_pattern({'name': '상승쐐기형', 'direction': '하락', 'confidence': 80.0 + (6 if cp <= lower_now else 0), 'breakout': lower_now, 'invalidation': upper_now, 'target': lower_now - width0, 'summary': '고점과 저점이 모두 높아지지만 하단선이 더 가파르게 올라가며 수렴하는 하락 반전형 패턴입니다.', 'points': recent, 'upper_line': upper, 'lower_line': lower})

    if len(sub) >= 35:

        c = sub['Close'].astype(float)

        pole_ret = float(c.iloc[-12] / (c.iloc[-27] + 1e-9) - 1)

        flag_line = np.polyfit(np.arange(12), c.tail(12).values, 1)[0] / (cp + 1e-9)

        if pole_ret >= 0.08 and flag_line < 0 and abs(flag_line) < 0.01:

            add_pattern({'name': '상승깃발형', 'direction': '상승', 'confidence': 69.0, 'breakout': float(c.tail(12).max()), 'invalidation': float(c.tail(12).min()), 'target': float(c.tail(12).max()) + abs(pole_ret) * cp, 'summary': '강한 상승 이후 짧은 하락/횡보 채널이 나온 뒤 재상승을 노리는 지속 패턴입니다.', 'points': []})

        if pole_ret <= -0.08 and flag_line > 0 and abs(flag_line) < 0.01:

            add_pattern({'name': '하락깃발형', 'direction': '하락', 'confidence': 69.0, 'breakout': float(c.tail(12).min()), 'invalidation': float(c.tail(12).max()), 'target': float(c.tail(12).min()) - abs(pole_ret) * cp, 'summary': '강한 하락 이후 짧은 반등 채널이 나온 뒤 재하락을 노리는 지속 패턴입니다.', 'points': []})

    if len(sub) >= 60:

        c = sub['Close'].astype(float)

        left = float(c.iloc[-60:-35].max())

        bottom = float(c.iloc[-40:-15].min())

        right = float(c.iloc[-20:-5].max())

        handle_low = float(c.iloc[-8:].min())

        if _pct_similarity(left, right) <= 0.08 and bottom < min(left, right) * 0.9 and handle_low > bottom * 1.05:

            add_pattern({'name': '컵앤핸들', 'direction': '상승', 'confidence': 66.0 + (4 if cp >= right else 0), 'breakout': right, 'invalidation': handle_low, 'target': right + (right - bottom), 'summary': '둥근 바닥 회복 후 짧은 손잡이 조정을 거쳐 재상승을 노리는 상승 지속 패턴입니다.', 'points': []})

        left_l = float(c.iloc[-60:-35].min())

        top_m = float(c.iloc[-40:-15].max())

        right_l = float(c.iloc[-20:-5].min())

        handle_h = float(c.iloc[-8:].max())

        if _pct_similarity(left_l, right_l) <= 0.08 and top_m > max(left_l, right_l) * 1.1 and handle_h < top_m * 0.98:

            add_pattern({'name': '역컵앤핸들', 'direction': '하락', 'confidence': 66.0 + (4 if cp <= right_l else 0), 'breakout': right_l, 'invalidation': handle_h, 'target': right_l - (top_m - right_l), 'summary': '둥근 천장 이후 짧은 반등 손잡이를 만들고 재하락을 노리는 패턴입니다.', 'points': []})

    dedup = {}

    for p in candidates:

        def _last_idx(x):

            pts = x.get('points') or []

            return max(int(q['idx']) for q in pts) if pts else n_sub - 1

        if p['name'] not in dedup:

            dedup[p['name']] = p

        else:

            old = dedup[p['name']]

            if (_last_idx(p), float(p.get('confidence', 0))) > (_last_idx(old), float(old.get('confidence', 0))):

                dedup[p['name']] = p

    patterns = list(dedup.values())

    patterns = _apply_pattern_freshness(patterns, sub, max_age=max_age, include_expired=include_expired)

    for p in patterns:

        p['strategy'] = _pattern_strategy(p)

    best = patterns[0] if patterns else None

    return {'patterns': patterns, 'best': best, 'pivots': pivots, 'sub': sub, 'max_age': max_age}

def render_pattern_chart(df: pd.DataFrame, ind: Dict, pattern_result: Dict, title: str, mobile: bool = False):
    # [패턴차트-튜닝] 패턴 차트 전용 튜닝 함수
    # 초보자 안내: 차트 패턴(삼각수렴, 박스돌파 등)을 그리는 차트입니다.
    # - title: 차트 제목
    # - pattern_result: 감지된 패턴 정보
    # - row_heights / vertical_spacing 을 바꾸면 위아래 패널 비율이 바뀝니다.

    sub = pattern_result.get('sub', df.tail(min(len(df), 140)).copy())

    best = pattern_result.get('best')

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=(0.085 if not mobile else 0.070), row_heights=[0.72, 0.28])

    fig.add_trace(go.Candlestick(x=sub.index, open=sub['Open'], high=sub['High'], low=sub['Low'], close=sub['Close'], increasing_line_color=P['up'], decreasing_line_color=P['dn'], increasing_fillcolor='rgba(255,77,109,0.78)', decreasing_fillcolor='rgba(77,171,247,0.80)', showlegend=False), row=1, col=1)

    fig.add_trace(go.Scatter(x=sub.index, y=ind['ma20'].reindex(sub.index), mode='lines', name='MA20', line=dict(color=P['ma20'], width=1.8), showlegend=False, hovertemplate='<b>MA20</b><br>날짜: %{x}<br>값: %{y:,.0f}<extra></extra>'), row=1, col=1)

    fig.add_trace(go.Scatter(x=sub.index, y=ind['ma60'].reindex(sub.index), mode='lines', name='MA60', line=dict(color=P['ma60'], width=1.6), showlegend=False, hovertemplate='<b>MA60</b><br>날짜: %{x}<br>값: %{y:,.0f}<extra></extra>'), row=1, col=1)
    fig = add_current_position_marker(fig, sub.index[-1], float(sub["Close"].iloc[-1]), row=1, col=1, label="패턴 현재가", price_fmt=",.0f", opinion=build_current_position_opinion(sub, ind, panel="pattern", value=float(sub["Close"].iloc[-1])))

    if best:

        pts = best.get('points', []) or []

        if pts:

            fig.add_trace(go.Scatter(x=[p['date'] for p in pts], y=[p['price'] for p in pts], mode='lines+markers+text', text=[p['type'] for p in pts], textposition='top center', marker=dict(size=10, color='#ffd166', line=dict(color='#111', width=1.2)), line=dict(color='#ffd166', width=2), showlegend=False, hovertemplate=f"<b>{best['name']}</b><br>날짜: %{{x}}<br>가격: %{{y:,.0f}}<extra></extra>"), row=1, col=1)

        if best.get('upper_line'):

            line = best['upper_line']

            x0, x1 = 0, len(sub) - 1

            fig.add_trace(go.Scatter(x=[sub.index[0], sub.index[-1]], y=[_line_y(line, x0), _line_y(line, x1)], mode='lines', line=dict(color='rgba(99,179,237,0.95)', width=1.8, dash='dash'), showlegend=False, hovertemplate='<b>상단 추세선</b><extra></extra>'), row=1, col=1)

        if best.get('lower_line'):

            line = best['lower_line']

            x0, x1 = 0, len(sub) - 1

            fig.add_trace(go.Scatter(x=[sub.index[0], sub.index[-1]], y=[_line_y(line, x0), _line_y(line, x1)], mode='lines', line=dict(color='rgba(255,77,109,0.95)', width=1.8, dash='dash'), showlegend=False, hovertemplate='<b>하단 추세선</b><extra></extra>'), row=1, col=1)

        if best.get('breakout') is not None:

            fig.add_hline(y=float(best['breakout']), line_color=P['warn'] if best.get('direction') == '상승' else P['dn'], line_width=1.4, line_dash='dot', row=1, col=1)

        if best.get('invalidation') is not None:

            fig.add_hline(y=float(best['invalidation']), line_color=P['accent'], line_width=1.0, line_dash='dash', row=1, col=1)

        if best.get('target') is not None:

            fig.add_hline(y=float(best['target']), line_color=P['up'] if best.get('direction') == '상승' else P['dn'], line_width=1.0, line_dash='longdash', row=1, col=1)

        if best.get('start_date') is not None and best.get('end_date') is not None:

            fig.add_vrect(x0=best['start_date'], x1=best['end_date'], fillcolor='rgba(255,209,102,0.07)', line_width=1, line_color='rgba(255,209,102,0.45)', line_dash='dot', row=1, col=1)

            # [CHART_TITLE_SEARCH: 차트 패턴 분석 (최신성 우선) / 대표 패턴 차트] 아래 [BOXPOS_001] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_001_PATTERN_render_pattern_chart] 패턴 차트: 패턴 구간 종료 표시 박스 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(x=best['end_date'], xref='x', y=1.0, yref='paper', text=f"<b>패턴 구간 종료 · {best.get('bars_since_end', '?')}봉 전</b>", showarrow=False, xanchor='left', yanchor='bottom', font=dict(size=9, color=P['warn'], family=FONT_MONO), bgcolor='rgba(5,9,17,0.88)', bordercolor='rgba(255,209,102,0.45)', borderwidth=1)

        bo = best.get('breakout_info')

        if bo is not None and best.get('breakout') is not None:

            bo_color = P['up'] if bo.get('vol_confirmed') else P['warn']

            bo_label = '돌파 확인(거래량 OK)' if bo.get('vol_confirmed') else '돌파(거래량 미흡)'

            fig.add_trace(go.Scatter(x=[bo['date']], y=[float(best['breakout'])], mode='markers', showlegend=False, marker=dict(symbol='star', size=17, color=bo_color, line=dict(color='#ffffff', width=1.3)), hovertemplate=f"<b>{bo_label}</b><br>날짜: %{{x}}<br>가격: %{{y:,.0f}}<br>돌파봉 거래량 {bo['vol_ratio']:.2f}배 (기준 1.25배)<extra></extra>"), row=1, col=1)

            # [CHART_TITLE_SEARCH: 차트 패턴 분석 (최신성 우선) / 대표 패턴 차트] 아래 [BOXPOS_002] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_002_PATTERN_render_pattern_chart] 패턴 차트: 돌파/이탈 신호 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(x=bo['date'], y=float(best['breakout']), xref='x', yref='y', text=f"<b>{bo_label}</b>", showarrow=True, arrowhead=2, arrowwidth=1.2, ax=35, ay=-40, font=dict(size=9, color=bo_color, family=FONT_MONO), bgcolor='rgba(5,9,17,0.92)', bordercolor=bo_color, borderwidth=1)

        stage_txt = best.get('stage', best.get('status', '관찰'))

        fresh_txt = f" · 신선도 {best.get('freshness', 0):.0f}" if best.get('freshness') is not None else ""

        # [CHART_TITLE_SEARCH: 차트 패턴 분석 (최신성 우선) / 대표 패턴 차트] 아래 [BOXPOS_003] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
        # [BOXPOS_003_PATTERN_render_pattern_chart] 패턴 차트: 좌상단 패턴 요약 배너 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
        fig.add_annotation(x=0.01, xref='paper', y=0.98, yref='paper', text=f"<b>{best['name']}</b> · {best.get('direction','중립')} · {stage_txt} · 신뢰도 {best.get('confidence',0):.1f}{fresh_txt}", showarrow=False, xanchor='left', yanchor='bottom', bgcolor='rgba(5,9,17,0.92)', bordercolor=P['border2'], borderwidth=1, font=dict(color=P['txt'], family=FONT_MONO, size=11))

    fig.add_trace(go.Bar(x=sub.index, y=sub['Volume'], marker_color=['rgba(255,77,109,0.55)' if c >= o else 'rgba(77,171,247,0.55)' for o, c in zip(sub['Open'], sub['Close'])], showlegend=False, hovertemplate='<b>거래량</b><br>날짜: %{x}<br>거래량: %{y:,.0f}<extra></extra>'), row=2, col=1)
    fig = add_series_current_marker(fig, sub, sub['Volume'], row=2, label="패턴 현재 거래량", panel="volume", ind=ind, color=P["warn"], price_fmt=",.0f")

    _pat_x_end = route_callouts_to_right_blank_space(fig, sub, ind, mobile=mobile)

    # 패턴 차트 전체 스타일
    fig.update_layout(template='plotly_dark', height=(700 if mobile else 960), paper_bgcolor=P['bg_base'], plot_bgcolor=P['bg_panel'], font=dict(color=P['txt'], family=FONT_MONO, size=(PATTERN_TUNE['FONT_SIZE_MOBILE'] if mobile else PATTERN_TUNE['FONT_SIZE_PC'])), margin=(dict(l=26, r=18, t=76, b=46) if mobile else dict(l=PATTERN_TUNE['MARGIN_LEFT'], r=PATTERN_TUNE['MARGIN_RIGHT'], t=PATTERN_TUNE['MARGIN_TOP'], b=PATTERN_TUNE['MARGIN_BOTTOM'])), title=None, showlegend=False, xaxis_rangeslider_visible=False, dragmode=(False if mobile else 'zoom'))

    fig.update_xaxes(range=[sub.index[0], sub.index[-1]])
    for r in [1, 2]:

        fig.update_xaxes(row=r, col=1, showgrid=False, showticklabels=True, tickformatstops=HTS_TICKFORMATSTOPS, nticks=30, tickangle=-45, automargin=True, tickfont=dict(color=P["txt2"], size=10, family=FONT_MONO))

        fig.update_yaxes(row=r, col=1, gridcolor='rgba(255,255,255,0.07)')

    period_text = f"{sub.index[0].strftime('%Y-%m-%d')} ~ {sub.index[-1].strftime('%Y-%m-%d')}"
    best_name = best.get('name', '패턴') if best else '패턴'
    add_row_banner(fig, "yaxis", f"① 대표 차트 패턴 · {best_name}", [("패턴선", P["warn"]), ("돌파/이탈", P["up"]), ("무효화", P["accent"]), ("목표", P["dn"])], period_text)
    add_row_banner(fig, "yaxis2", "② 패턴 거래량", [("Volume", P["accent"])], "돌파 거래량 확인")
    fig = apply_smart_annotation_layout(fig, sub, mobile=mobile, reserve_right_rail=True, chart_name="pattern")
    fig = cleanup_old_chart_annotations(fig, sub, recent_bars=45)
    return fig

APP_DIR = Path(__file__).resolve().parent
VERSION_FILE = APP_DIR / "VERSION"
README_FILE = APP_DIR / "README.md"
USER_GUIDE_FILE = APP_DIR / "USER_GUIDE.md"
RELEASE_NOTES_FILE = APP_DIR / "RELEASE_NOTES.md"
EXPORTS_DIR = APP_DIR / "exports"
CHARTS_DIR = EXPORTS_DIR / "charts"
REPORTS_DIR = EXPORTS_DIR / "reports"
SETTINGS_DIR = APP_DIR / "settings"
DATA_DIR = APP_DIR / "data"

for _d in [EXPORTS_DIR, CHARTS_DIR, REPORTS_DIR, SETTINGS_DIR, DATA_DIR]:
    try:
        _d.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass

WATCHLIST_FILE = SETTINGS_DIR / "watchlist.json"
SETTINGS_FILE = SETTINGS_DIR / "user_settings.json"
PORTFOLIO_FILE = SETTINGS_DIR / "portfolio.json"
PRICE_ALERTS_FILE = SETTINGS_DIR / "price_alerts.json"

def load_app_version() -> str:
    try:
        if VERSION_FILE.exists():
            return VERSION_FILE.read_text(encoding="utf-8-sig").strip()
    except Exception:
        pass
    return "22.0F"

APP_VERSION = load_app_version()

def load_json_file(path: Path, default):
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        pass
    return default

def save_json_file(path: Path, data) -> bool:
    try:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return True
    except Exception:
        return False

def save_text_file(path: Path, content: str, encoding: str = 'utf-8') -> bool:
    try:
        path.write_text(content, encoding=encoding)
        return True
    except Exception:
        return False

def save_binary_file(path: Path, content: bytes) -> bool:
    try:
        path.write_bytes(content)
        return True
    except Exception:
        return False

def normalize_watchlist(items) -> List[str]:
    out = []
    for x in items or []:
        s = str(x).strip()
        if s and s not in out:
            out.append(s)
    return out

def load_watchlist() -> List[str]:
    data = load_json_file(WATCHLIST_FILE, [])
    return normalize_watchlist(data if isinstance(data, list) else [])

def save_watchlist(items: List[str]) -> bool:
    return save_json_file(WATCHLIST_FILE, normalize_watchlist(items))

def load_user_settings() -> Dict:
    data = load_json_file(SETTINGS_FILE, {})
    return data if isinstance(data, dict) else {}

def save_user_settings(data: Dict) -> bool:
    return save_json_file(SETTINGS_FILE, data)

def load_portfolio_file() -> List[Dict]:
    data = load_json_file(PORTFOLIO_FILE, [])
    out = []
    if isinstance(data, list):
        for e in data:
            try:
                out.append({"name": str(e.get("name", "")), "qty": int(e.get("qty", 0)), "avg": float(e.get("avg", 0.0)), "cur": float(e.get("cur", 0.0))})
            except Exception:
                continue
    return out

def save_portfolio_file(items: List[Dict]) -> bool:
    return save_json_file(PORTFOLIO_FILE, items)

def load_price_alerts() -> List[Dict]:
    data = load_json_file(PRICE_ALERTS_FILE, [])
    out = []
    if isinstance(data, list):
        for e in data:
            try:
                out.append({"symbol": str(e.get("symbol", "")), "price": float(e.get("price", 0.0)), "direction": str(e.get("direction", "이상")), "memo": str(e.get("memo", ""))})
            except Exception:
                continue
    return out

def save_price_alerts(items: List[Dict]) -> bool:
    return save_json_file(PRICE_ALERTS_FILE, items)

def evaluate_price_alerts(alerts_list: List[Dict], symbol_name: str, current_price: float) -> List[Dict]:
    results = []
    for a in alerts_list:
        if str(a.get("symbol", "")).strip() != str(symbol_name).strip():
            continue
        target = float(a.get("price", 0.0))
        direction = str(a.get("direction", "이상"))
        hit = current_price >= target if direction == "이상" else current_price <= target
        gap_pct = (current_price / target - 1) * 100 if target > 0 else 0.0
        results.append({**a, "hit": hit, "gap_pct": gap_pct})
    return results

def figure_to_png_bytes(fig, width: int = 1600, height: int = 900, scale: int = 2):
    try:
        return fig.to_image(format="png", width=width, height=height, scale=scale)
    except Exception:
        try:
            import plotly.io as pio
            return pio.to_image(fig, format="png", width=width, height=height, scale=scale)
        except Exception:
            return None

def text_to_pdf_bytes(title: str, text: str):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        from reportlab.pdfgen import canvas
        buf = BytesIO()
        c = canvas.Canvas(buf, pagesize=A4)
        width, height = A4
        font_name = 'Helvetica'
        for candidate in ['HYSMyeongJo-Medium', 'HYGothic-Medium', 'Helvetica']:
            try:
                if candidate != 'Helvetica':
                    pdfmetrics.registerFont(UnicodeCIDFont(candidate))
                font_name = candidate
                break
            except Exception:
                continue
        y = height - 40
        c.setFont(font_name, 12)
        for line in [title, '-' * 60] + text.splitlines():
            if y < 40:
                c.showPage()
                c.setFont(font_name, 12)
                y = height - 40
            c.drawString(35, y, str(line)[:120])
            y -= 16
        c.save()
        return buf.getvalue()
    except Exception:
        return None

def render_figure_export_buttons(fig, base_name: str, include_png: bool = True) -> None:
    """차트 내보내기 버튼.

    성능 최적화: 기존에는 화면이 렌더링될 때마다 모든 Plotly 차트를 PNG로 즉시 변환했습니다.
    kaleido 변환은 매우 무거워서 탭이 많을수록 앱 초기 로딩이 크게 느려졌습니다.
    이제 HTML은 즉시 제공하고, PNG는 사용자가 버튼을 눌렀을 때만 생성합니다.
    """
    c1, c2, c3, c4 = st.columns(4)
    html_bytes = fig.to_html(include_plotlyjs='cdn').encode('utf-8')
    c1.download_button(f"🌐 HTML 다운로드", data=html_bytes, file_name=f"{base_name}.html", mime="text/html", use_container_width=True, help="가장 빠른 저장 방식입니다.")

    png_key = f"png_bytes_{base_name}"
    if include_png:
        if c2.button("🖼 PNG 생성", key=f"gen_png_{base_name}", use_container_width=True, help="누를 때만 PNG를 생성합니다. kaleido 설치가 필요합니다."):
            with st.spinner("PNG 생성 중..."):
                st.session_state[png_key] = figure_to_png_bytes(fig)
        if st.session_state.get(png_key) is not None:
            c2.download_button("⬇️ PNG 다운로드", data=st.session_state[png_key], file_name=f"{base_name}.png", mime="image/png", use_container_width=True, key=f"down_png_{base_name}")
    else:
        c2.info("PNG 비활성")

    if c3.button("💾 HTML 폴더저장", key=f"save_html_{base_name}", use_container_width=True):
        ok = save_binary_file(CHARTS_DIR / f"{base_name}.html", html_bytes)
        st.success(f"저장 완료: {CHARTS_DIR / (base_name + '.html')}") if ok else st.error("HTML 저장 실패")

    if st.session_state.get(png_key) is not None:
        if c4.button("💾 PNG 폴더저장", key=f"save_png_{base_name}", use_container_width=True):
            ok = save_binary_file(CHARTS_DIR / f"{base_name}.png", st.session_state[png_key])
            st.success(f"저장 완료: {CHARTS_DIR / (base_name + '.png')}") if ok else st.error("PNG 저장 실패")
    else:
        c4.caption("PNG는 생성 후 저장")

def load_text_file(path: Path) -> str:
    try:
        if path.exists():
            return path.read_text(encoding='utf-8-sig')
    except Exception:
        pass
    return ''

def get_local_ip() -> str:
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(1.5)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return str(ip)
    except Exception:
        try:
            return str(socket.gethostbyname(socket.gethostname()))
        except Exception:
            return "127.0.0.1"

def get_server_port() -> int:
    try:
        from streamlit import config as st_config
        return int(st_config.get_option("server.port"))
    except Exception:
        return 8501

def make_qr_svg(url: str) -> Optional[str]:
    try:
        import qrcode
        import qrcode.image.svg
        img = qrcode.make(url, image_factory=qrcode.image.svg.SvgPathImage, box_size=12, border=2)
        buf = BytesIO()
        img.save(buf)
        return buf.getvalue().decode("utf-8")
    except Exception:
        return None

def render_mobile_access_panel() -> None:
    ip = get_local_ip()
    port = get_server_port()
    url = f"http://{ip}:{port}"
    st.markdown(f"**접속 주소** : `{url}`")
    st.caption("스마트폰이 PC와 같은 와이파이에 연결되어 있어야 합니다.")
    svg = make_qr_svg(url)
    if svg is not None:
        svg_inner = re.sub(r"<\?xml[^>]*\?>", "", svg).strip()
        st.markdown(f"<div style='background:#ffffff;border-radius:12px;padding:10px;width:190px;margin:0 auto;'>{svg_inner}</div>", unsafe_allow_html=True)
        st.caption("📷 폰 카메라로 QR을 스캔하면 바로 열립니다.")
    else:
        st.info("QR코드는 `pip install qrcode` 후 다시 실행하면 표시됩니다.")
    with st.expander("📡 접속이 안 될 때 점검", expanded=False):
        st.markdown("1. **같은 와이파이**인지 확인\n2. **Windows 방화벽**에서 Python 허용\n3. 회사망 등 AP 격리 환경에서는 기기 간 접속이 차단될 수 있습니다\n4. 어디서나 접속하려면 클라우드 배포 가이드를 참고하세요")


# =============================================================================
# [DRAGGABLE_BOX_UPGRADE] Plotly 차트 박스/풍선 마우스 이동 + 위치 영구 저장 모드
# -----------------------------------------------------------------------------
# 목적:
#   모든 Plotly 차트의 annotation 박스/풍선을 마우스로 직접 이동하고,
#   이동한 좌표를 브라우저 localStorage에 자동 저장하여 새로고침/재실행 후에도 유지합니다.
#
# 저장 방식:
#   - 저장 위치: 브라우저 localStorage
#   - 저장 키  : qt_annpos_v35::<차트키>
#   - 적용 범위: 같은 브라우저/같은 도메인에서 유지
#
# 한계:
#   - Python 서버 파일에 저장하는 방식이 아니므로 다른 브라우저/다른 PC에는 자동 동기화되지 않습니다.
#   - HTML/PNG 다운로드는 Python 원본 fig 기준이므로, 브라우저에서 드래그한 위치가 다운로드물에 반영되지는 않습니다.
# =============================================================================
DRAGGABLE_CHART_CONFIG = {
    "responsive": True,
    # 마우스 휠 스크롤 때 차트가 확대/축소되는 불편을 막기 위해 기본 OFF.
    # 확대는 Plotly 툴바의 zoom/pan 버튼으로 수행하세요.
    "scrollZoom": False,
    "displaylogo": False,
    "editable": True,
    "edits": {
        "annotationPosition": True,
        "annotationTail": True,
        "annotationText": False,
        "titleText": False,
        "axisTitleText": False,
        "legendText": False,
        "colorbarTitleText": False,
        "legendPosition": True,
        "shapePosition": True,
        "colorbarPosition": True,
    },
    "modeBarButtonsToAdd": ["drawline", "drawrect", "eraseshape"],
}

STATIC_CHART_CONFIG = {
    "responsive": True,
    "scrollZoom": False,
    "displaylogo": False,
}


def _chart_box_drag_enabled() -> bool:
    try:
        return bool(st.session_state.get("drag_boxes_mode", True))
    except Exception:
        return True


def _chart_box_persist_enabled() -> bool:
    try:
        return bool(st.session_state.get("persist_box_positions", True))
    except Exception:
        return True


def _chart_position_lock_enabled() -> bool:
    """박스·말풍선·차트 확대/이동 전체 잠금 여부."""
    try:
        return bool(st.session_state.get("lock_chart_positions", False))
    except Exception:
        return False


def _chart_scroll_zoom_enabled() -> bool:
    """마우스 휠 확대 허용 여부. 기본은 False."""
    try:
        return bool(st.session_state.get("chart_scroll_zoom_enabled", False)) and not _chart_position_lock_enabled()
    except Exception:
        return False


def _chart_group_select_enabled() -> bool:
    """차트별 주황색 버튼이 안 보일 때도 사이드바에서 그룹 선택 모드를 강제 활성화합니다."""
    try:
        return bool(st.session_state.get("group_select_mode", False)) and not _chart_position_lock_enabled()
    except Exception:
        return False


def _safe_chart_storage_key(chart_key: Optional[str] = None, fig=None) -> str:
    """localStorage용 차트 키 생성. chart_key가 없으면 호출 위치 기반으로 안정적인 키를 만듭니다."""
    try:
        import inspect
        if not chart_key:
            caller = inspect.stack()[2]
            fn = str(caller.function or "chart")
            ln = int(caller.lineno or 0)
            title = ""
            try:
                title = str(getattr(getattr(fig, "layout", None), "title", None).text or "")[:48]
            except Exception:
                title = ""
            chart_key = f"{fn}_{ln}_{title}"
    except Exception:
        chart_key = chart_key or "chart"
    key = re.sub(r"[^0-9A-Za-z가-힣_.:-]+", "_", str(chart_key)).strip("_")
    return key[:160] or "chart"


def _figure_component_height(fig, extra: int = 56) -> int:
    try:
        h = int(getattr(fig.layout, "height", None) or 650)
    except Exception:
        h = 650
    return max(360, min(2600, h + extra))


def prepare_draggable_annotations(fig):
    """annotation이 마우스 이벤트를 받도록 captureevents를 켭니다."""
    try:
        if getattr(fig.layout, "annotations", None):
            fig.update_annotations(captureevents=True)
    except Exception:
        pass
    return fig


def render_persistent_draggable_plotly_chart(fig, chart_key: Optional[str] = None, use_container_width: bool = True, **kwargs):
    """Plotly 차트를 HTML 컴포넌트로 렌더링하고 annotation 이동 좌표를 localStorage에 저장/복원합니다."""
    try:
        import uuid
        import json as _json
        import plotly.io as pio
        import streamlit.components.v1 as components

        fig = prepare_draggable_annotations(fig)
        storage_key = "qt_annpos_v35::" + _safe_chart_storage_key(chart_key, fig=fig)
        div_id = "qt_plot_" + uuid.uuid4().hex
        height = _figure_component_height(fig)
        plot_height = max(320, height - 46)

        config = dict(DRAGGABLE_CHART_CONFIG)
        locked = _chart_position_lock_enabled()
        config["scrollZoom"] = _chart_scroll_zoom_enabled()
        if locked or not _chart_box_drag_enabled():
            config["editable"] = False
            config["edits"] = {}
        if locked:
            # 저장된 위치를 보는 전용 모드: 휠 확대, 드래그 이동, 모드바 확대 버튼을 제거해 전체 위치를 고정합니다.
            config["scrollZoom"] = False
            config["modeBarButtonsToRemove"] = [
                "zoom2d", "pan2d", "select2d", "lasso2d", "zoomIn2d", "zoomOut2d",
                "autoScale2d", "resetScale2d", "drawline", "drawrect", "eraseshape"
            ]

        # CDN 방식은 HTML 크기를 작게 유지합니다. 네트워크가 막힌 환경에서는 st.plotly_chart fallback을 사용하세요.
        plot_html = pio.to_html(
            fig,
            include_plotlyjs="cdn",
            full_html=False,
            config=config,
            div_id=div_id,
            default_width="100%" if use_container_width else None,
            default_height=f"{plot_height}px",
            validate=False,
        )
        storage_key_js = _json.dumps(storage_key, ensure_ascii=False)
        drag_enabled_js = "true" if _chart_box_drag_enabled() else "false"
        persist_enabled_js = "true" if _chart_box_persist_enabled() else "false"
        lock_enabled_js = "true" if _chart_position_lock_enabled() else "false"
        group_default_js = "true" if _chart_group_select_enabled() else "false"

        html_doc = f"""
<div class="qt-persist-wrap" style="width:100%;">
  <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:0 0 6px 0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;font-size:12px;color:#9db4cf;position:sticky;top:0;z-index:2147483647;background:rgba(5,9,17,0.88);padding:3px 0;">
    <button id="{div_id}_group" title="클릭 후 차트 위에서 마우스로 사각형 범위를 그리면 박스들이 선택됩니다. 선택 후 드래그하면 한꺼번에 이동합니다." style="background:linear-gradient(135deg,#f59e0b,#d97706);color:#08111f;border:1px solid rgba(255,209,102,0.95);border-radius:8px;padding:4px 10px;font-size:12px;font-weight:900;cursor:pointer;box-shadow:0 0 0 1px rgba(255,209,102,0.18);">□ 박스 범위선택</button>
    <button id="{div_id}_select_right" title="차트 오른쪽 rail에 있는 가격/지지/저항/상한가/하한가 박스들을 자동으로 선택합니다." style="background:#243b63;color:#e7f2ff;border:1px solid rgba(99,179,237,0.45);border-radius:7px;padding:3px 8px;font-size:12px;font-weight:800;cursor:pointer;">우측박스 전체선택</button>
    <button id="{div_id}_clear_sel" style="background:#13233a;color:#cfe8ff;border:1px solid rgba(99,179,237,0.28);border-radius:7px;padding:3px 8px;font-size:12px;cursor:pointer;">선택해제</button>
    <span style="padding:2px 7px;border:1px solid rgba(255,209,102,0.28);border-radius:999px;background:rgba(5,9,17,0.52);">📦 그룹선택 {'ON' if _chart_group_select_enabled() else 'OFF'}</span>
    <span style="padding:2px 7px;border:1px solid rgba(99,179,237,0.28);border-radius:999px;background:rgba(5,9,17,0.72);">🖱 박스 이동 {'OFF' if _chart_position_lock_enabled() else 'ON' if _chart_box_drag_enabled() else 'OFF'}</span>
    <span style="padding:2px 7px;border:1px solid rgba(99,179,237,0.18);border-radius:999px;background:rgba(5,9,17,0.52);">💾 위치 저장 {'ON' if _chart_box_persist_enabled() else 'OFF'}</span>
    <span style="padding:2px 7px;border:1px solid rgba(255,209,102,0.22);border-radius:999px;background:rgba(5,9,17,0.52);">🔒 전체 고정 {'ON' if _chart_position_lock_enabled() else 'OFF'}</span>
    <button id="{div_id}_reset" style="margin-left:auto;background:#13233a;color:#cfe8ff;border:1px solid rgba(99,179,237,0.35);border-radius:7px;padding:3px 8px;font-size:12px;cursor:pointer;">이 차트 위치 초기화</button>
    <span id="{div_id}_status" style="min-width:90px;text-align:right;color:#7fa6c8;"></span>
  </div>
  {plot_html}
</div>
<script>
(function() {{
  const gdId = { _json.dumps(div_id) };
  const storageKey = {storage_key_js};
  const dragEnabled = {drag_enabled_js};
  const persistEnabled = {persist_enabled_js};
  const lockEnabled = {lock_enabled_js};
  const groupDefault = {group_default_js};
  const statusEl = document.getElementById(gdId + '_status');
  const resetBtn = document.getElementById(gdId + '_reset');
  const groupBtn = document.getElementById(gdId + '_group');
  const selectRightBtn = document.getElementById(gdId + '_select_right');
  const clearSelBtn = document.getElementById(gdId + '_clear_sel');
  let applying = false;
  let groupMode = false;
  let selectedIdx = [];
  let groupOverlay = null;
  let selectRectEl = null;

  function setStatus(msg) {{
    if (statusEl) statusEl.textContent = msg || '';
  }}

  function cleanText(s) {{
    return String(s || '')
      .replace(/<[^>]*>/g, '')
      .replace(/[0-9.,:%+-]+/g, '#')
      .replace(new RegExp('\\\\s+', 'g'), ' ')
      .trim()
      .slice(0, 120);
  }}

  function snapshot(gd) {{
    const anns = (gd && gd.layout && gd.layout.annotations) ? gd.layout.annotations : [];
    return anns.map(function(a, i) {{
      return {{
        i: i,
        sig: cleanText(a.text),
        x: a.x,
        y: a.y,
        ax: a.ax,
        ay: a.ay,
        xref: a.xref,
        yref: a.yref,
        axref: a.axref,
        ayref: a.ayref,
        xanchor: a.xanchor,
        yanchor: a.yanchor,
        visible: a.visible
      }};
    }});
  }}

  function snapshotAxes(gd) {{
    const out = {{}};
    if (!gd || !gd.layout) return out;
    Object.keys(gd.layout).forEach(function(k) {{
      if (/^[xy]axis[0-9]*$/.test(k)) {{
        const ax = gd.layout[k] || {{}};
        if (Array.isArray(ax.range) && ax.range.length >= 2) {{
          out[k + '.range'] = [ax.range[0], ax.range[1]];
        }}
        if (ax.autorange !== undefined) out[k + '.autorange'] = ax.autorange;
      }}
    }});
    if (gd.layout.dragmode !== undefined) out['dragmode'] = gd.layout.dragmode;
    return out;
  }}

  function savePositions(gd) {{
    if (!persistEnabled || !dragEnabled || applying) return;
    try {{
      const payload = {{
        version: 3,
        savedAt: new Date().toISOString(),
        annotations: snapshot(gd),
        axes: snapshotAxes(gd)
      }};
      localStorage.setItem(storageKey, JSON.stringify(payload));
      setStatus('저장됨');
      setTimeout(function() {{ setStatus(''); }}, 1400);
    }} catch(e) {{
      setStatus('저장 실패');
      console.warn('annotation save failed', e);
    }}
  }}

  function applySavedPositions(gd) {{
    if (!persistEnabled || !gd || !gd.layout) return;
    let raw = null;
    try {{ raw = localStorage.getItem(storageKey); }} catch(e) {{ return; }}
    if (!raw) return;
    let payload = null;
    try {{ payload = JSON.parse(raw); }} catch(e) {{ return; }}
    const saved = Array.isArray(payload) ? payload : (payload.annotations || []);
    const savedAxes = (!Array.isArray(payload) && payload.axes && typeof payload.axes === 'object') ? payload.axes : {{}};
    if ((!Array.isArray(saved) || !saved.length) && !Object.keys(savedAxes).length) return;

    const anns = gd.layout.annotations || [];
    const used = {{}};
    const update = {{}};
    const props = ['x','y','ax','ay','xref','yref','axref','ayref','xanchor','yanchor','visible'];

    Object.keys(savedAxes).forEach(function(k) {{
      if (savedAxes[k] !== undefined && savedAxes[k] !== null) update[k] = savedAxes[k];
    }});

    saved.forEach(function(p, fallbackIndex) {{
      let idx = -1;
      if (p && p.sig) {{
        for (let i = 0; i < anns.length; i++) {{
          if (!used[i] && cleanText(anns[i].text) === p.sig) {{ idx = i; break; }}
        }}
      }}
      if (idx < 0 && Number.isInteger(p.i) && p.i >= 0 && p.i < anns.length && !used[p.i]) {{
        if (!p.sig || cleanText(anns[p.i].text) === p.sig) idx = p.i;
      }}
      if (idx < 0 || !anns[idx]) return;
      used[idx] = true;
      props.forEach(function(k) {{
        if (p[k] !== undefined && p[k] !== null) update['annotations[' + idx + '].' + k] = p[k];
      }});
    }});

    if (Object.keys(update).length) {{
      applying = true;
      Plotly.relayout(gd, update).then(function() {{
        applying = false;
        setStatus('복원됨');
        setTimeout(function() {{ setStatus(''); }}, 1400);
      }}).catch(function() {{ applying = false; }});
    }}
  }}


  function annNodes(gd) {{
    const raw = Array.from(gd.querySelectorAll('g.annotation, g[class*="annotation"]'));
    const seen = new Set();
    const out = [];
    raw.forEach(function(n) {{
      const g = n.closest('g.annotation') || n;
      if (!seen.has(g)) {{ seen.add(g); out.push(g); }}
    }});
    return out;
  }}

  function clearGroupSelection(gd) {{
    selectedIdx = [];
    annNodes(gd).forEach(function(n) {{
      n.classList.remove('qt-ann-selected');
      n.style.filter = '';
    }});
    setStatus(groupMode ? '그룹선택 ON' : '');
  }}

  function markGroupSelection(gd) {{
    const nodes = annNodes(gd);
    nodes.forEach(function(n, i) {{
      const on = selectedIdx.indexOf(i) >= 0;
      n.classList.toggle('qt-ann-selected', on);
      n.style.filter = on ? 'drop-shadow(0 0 5px #ffd166) drop-shadow(0 0 2px #ffffff)' : '';
    }});
    if (selectedIdx.length) setStatus('선택 ' + selectedIdx.length + '개');
  }}

  function rectsIntersect(a, b) {{
    return !(a.right < b.left || a.left > b.right || a.bottom < b.top || a.top > b.bottom);
  }}

  function axisNameFromRef(ref, xy) {{
    ref = String(ref || xy || '');
    ref = ref.replace(' domain', '');
    if (ref === xy) return xy + 'axis';
    const n = ref.replace(/[^0-9]/g, '');
    return xy + 'axis' + (n || '');
  }}

  function axisDelta(gd, ref, pixels, isY) {{
    try {{
      const full = gd._fullLayout || gd.layout || {{}};
      const axName = axisNameFromRef(ref, isY ? 'y' : 'x');
      const ax = full[axName];
      const size = full._size || {{w: gd.clientWidth || 800, h: gd.clientHeight || 500}};
      const domain = (ax && ax.domain) ? ax.domain : [0, 1];
      const pixSpan = Math.max(1, (isY ? size.h : size.w) * Math.abs(domain[1] - domain[0]));
      const range = (ax && ax.range) ? ax.range : [0, 1];
      let r0 = range[0], r1 = range[1];
      if (ax && ax.type === 'date') {{ r0 = new Date(r0).getTime(); r1 = new Date(r1).getTime(); }}
      else {{ r0 = Number(r0); r1 = Number(r1); }}
      if (!isFinite(r0) || !isFinite(r1)) return 0;
      const sign = isY ? -1 : 1;
      return sign * pixels * (r1 - r0) / pixSpan;
    }} catch(e) {{ return 0; }}
  }}

  function addDeltaToCoord(baseVal, delta, isDate) {{
    if (isDate) {{
      const t = new Date(baseVal).getTime();
      if (isFinite(t)) return new Date(t + delta).toISOString();
      return baseVal;
    }}
    const v = Number(baseVal);
    return isFinite(v) ? v + delta : baseVal;
  }}

  function buildGroupMoveUpdate(gd, bases, dx, dy) {{
    const update = {{}};
    const full = gd._fullLayout || gd.layout || {{}};
    bases.forEach(function(b) {{
      const i = b.i;
      const a = b.a || {{}};
      const showArrow = !!a.showarrow;
      if (showArrow) {{
        // 화살표 박스는 x/y(머리)가 실제 가격 위치, ax/ay(꼬리)가 박스 위치입니다.
        // 그룹 이동 시에는 머리가 아니라 박스 위치(ax/ay)를 이동합니다.
        if (!a.axref || a.axref === 'pixel') update['annotations[' + i + '].ax'] = (Number(a.ax || 0) + dx);
        else if (String(a.axref || '').indexOf('paper') >= 0 || String(a.axref || '').indexOf('domain') >= 0) update['annotations[' + i + '].ax'] = Number(a.ax || 0) + dx / Math.max(gd.clientWidth || 800, 1);
        else {{
          const axName = axisNameFromRef(a.axref || 'x', 'x');
          const isDate = full[axName] && full[axName].type === 'date';
          update['annotations[' + i + '].ax'] = addDeltaToCoord(a.ax, axisDelta(gd, a.axref || 'x', dx, false), isDate);
        }}
      }} else if (String(a.xref || '').indexOf('paper') >= 0 || String(a.xref || '').indexOf('domain') >= 0) update['annotations[' + i + '].x'] = Number(a.x || 0) + dx / Math.max(gd.clientWidth || 800, 1);
      else {{
        const axName = axisNameFromRef(a.xref || 'x', 'x');
        const isDate = full[axName] && full[axName].type === 'date';
        update['annotations[' + i + '].x'] = addDeltaToCoord(a.x, axisDelta(gd, a.xref || 'x', dx, false), isDate);
      }}
      if (showArrow) {{
        if (!a.ayref || a.ayref === 'pixel') update['annotations[' + i + '].ay'] = (Number(a.ay || 0) + dy);
        else if (String(a.ayref || '').indexOf('paper') >= 0 || String(a.ayref || '').indexOf('domain') >= 0) update['annotations[' + i + '].ay'] = Number(a.ay || 0) - dy / Math.max(gd.clientHeight || 500, 1);
        else {{
          const ayName = axisNameFromRef(a.ayref || 'y', 'y');
          const isDateY = full[ayName] && full[ayName].type === 'date';
          update['annotations[' + i + '].ay'] = addDeltaToCoord(a.ay, axisDelta(gd, a.ayref || 'y', dy, true), isDateY);
        }}
      }} else if (String(a.yref || '').indexOf('paper') >= 0 || String(a.yref || '').indexOf('domain') >= 0) update['annotations[' + i + '].y'] = Number(a.y || 0) - dy / Math.max(gd.clientHeight || 500, 1);
      else {{
        const ayName = axisNameFromRef(a.yref || 'y', 'y');
        const isDateY = full[ayName] && full[ayName].type === 'date';
        update['annotations[' + i + '].y'] = addDeltaToCoord(a.y, axisDelta(gd, a.yref || 'y', dy, true), isDateY);
      }}
    }});
    return update;
  }}

  function setupGroupMove(gd) {{
    if (lockEnabled) {{
      if (groupBtn) groupBtn.disabled = true;
      if (clearSelBtn) clearSelBtn.disabled = true;
      return;
    }}
    const wrap = gd.closest('.qt-persist-wrap') || gd.parentElement;
    if (!wrap) return;
    wrap.style.position = 'relative';
    const style = document.createElement('style');
    style.textContent = '.qt-select-rect{{position:absolute;border:1.5px dashed #ffd166;background:rgba(255,209,102,0.13);pointer-events:none;z-index:2147483646}}.qt-group-overlay{{position:absolute;z-index:2147483645;cursor:crosshair;background:rgba(0,0,0,0);}}.qt-group-overlay.moving{{cursor:move;}}';
    wrap.appendChild(style);
    groupOverlay = document.createElement('div');
    groupOverlay.className = 'qt-group-overlay';
    groupOverlay.style.display = 'none';
    wrap.appendChild(groupOverlay);

    function positionOverlay() {{
      const gr = gd.getBoundingClientRect();
      const wr = wrap.getBoundingClientRect();
      let left = gr.left, top = gr.top, right = gr.right, bottom = gr.bottom;
      // 오른쪽 rail의 박스들이 plot div 경계 밖으로 보이는 경우도 선택 가능하도록 annotation bbox까지 포함합니다.
      annNodes(gd).forEach(function(n) {{
        try {{
          const br = n.getBoundingClientRect();
          if (br.width || br.height) {{
            left = Math.min(left, br.left - 24);
            top = Math.min(top, br.top - 24);
            right = Math.max(right, br.right + 36);
            bottom = Math.max(bottom, br.bottom + 24);
          }}
        }} catch(e) {{}}
      }});
      groupOverlay.style.left = (left - wr.left) + 'px';
      groupOverlay.style.top = (top - wr.top) + 'px';
      groupOverlay.style.width = Math.max(40, right - left) + 'px';
      groupOverlay.style.height = Math.max(40, bottom - top) + 'px';
    }}

    function setGroupMode(on) {{
      groupMode = !!on;
      positionOverlay();
      groupOverlay.style.display = groupMode ? 'block' : 'none';
      if (groupBtn) {{
        groupBtn.textContent = groupMode ? '☑ 그룹선택 ON — 이동할 박스들을 드래그로 선택' : '□ 박스 범위선택';
        groupBtn.style.background = groupMode ? 'linear-gradient(135deg,#22c55e,#16a34a)' : 'linear-gradient(135deg,#f59e0b,#d97706)';
      }}
      if (!groupMode) clearGroupSelection(gd);
      else setStatus('드래그로 박스 범위 선택');
    }}

    if (groupBtn) groupBtn.onclick = function() {{ setGroupMode(!groupMode); }};
    if (selectRightBtn) selectRightBtn.onclick = function() {{
      setGroupMode(true);
      positionOverlay();
      const gr = gd.getBoundingClientRect();
      const threshold = gr.left + gr.width * 0.68;
      selectedIdx = [];
      annNodes(gd).forEach(function(n, i) {{
        try {{
          const br = n.getBoundingClientRect();
          const txt = (n.textContent || '').trim();
          // 오른쪽 rail 또는 가격/레벨 박스 키워드가 있는 annotation을 선택합니다.
          const isRight = br.left >= threshold || br.right >= gr.right - 12;
          const isLevel = /(상한|하한|지지|저항|현재가|POC|VAH|VAL|CPR|Fib|확장|AVWAP|ATR|스탑|중심|전환|기준)/.test(txt);
          if ((isRight || isLevel) && (br.width || br.height)) selectedIdx.push(i);
        }} catch(e) {{}}
      }});
      markGroupSelection(gd);
    }};
    if (clearSelBtn) clearSelBtn.onclick = function() {{ clearGroupSelection(gd); }};
    window.addEventListener('resize', positionOverlay);

    let mode = null, sx = 0, sy = 0, bases = [];
    groupOverlay.addEventListener('mousedown', function(e) {{
      if (!groupMode) return;
      e.preventDefault(); e.stopPropagation();
      positionOverlay();
      sx = e.clientX; sy = e.clientY;
      if (selectedIdx.length && !e.shiftKey && !e.altKey) {{
        mode = 'move';
        groupOverlay.classList.add('moving');
        const anns = gd.layout.annotations || [];
        bases = selectedIdx.map(function(i) {{ return {{i: i, a: Object.assign({{}}, anns[i] || {{}})}}; }});
      }} else {{
        mode = 'select';
        if (selectRectEl) selectRectEl.remove();
        selectRectEl = document.createElement('div');
        selectRectEl.className = 'qt-select-rect';
        wrap.appendChild(selectRectEl);
        selectRectEl.style.left = (sx - wrap.getBoundingClientRect().left) + 'px';
        selectRectEl.style.top = (sy - wrap.getBoundingClientRect().top) + 'px';
        selectRectEl.style.width = '0px'; selectRectEl.style.height = '0px';
      }}
    }});

    window.addEventListener('mousemove', function(e) {{
      if (!groupMode || !mode) return;
      e.preventDefault();
      if (mode === 'select' && selectRectEl) {{
        const wr = wrap.getBoundingClientRect();
        const x0 = Math.min(sx, e.clientX), y0 = Math.min(sy, e.clientY);
        const x1 = Math.max(sx, e.clientX), y1 = Math.max(sy, e.clientY);
        selectRectEl.style.left = (x0 - wr.left) + 'px';
        selectRectEl.style.top = (y0 - wr.top) + 'px';
        selectRectEl.style.width = (x1 - x0) + 'px';
        selectRectEl.style.height = (y1 - y0) + 'px';
      }} else if (mode === 'move') {{
        const dx = e.clientX - sx, dy = e.clientY - sy;
        Plotly.relayout(gd, buildGroupMoveUpdate(gd, bases, dx, dy));
      }}
    }}, true);

    window.addEventListener('mouseup', function(e) {{
      if (!groupMode || !mode) return;
      e.preventDefault();
      if (mode === 'select') {{
        const x0 = Math.min(sx, e.clientX), y0 = Math.min(sy, e.clientY);
        const x1 = Math.max(sx, e.clientX), y1 = Math.max(sy, e.clientY);
        const selRect = {{left:x0, top:y0, right:x1, bottom:y1}};
        selectedIdx = [];
        annNodes(gd).forEach(function(n, i) {{
          const br = n.getBoundingClientRect();
          if ((x1 - x0) > 8 && (y1 - y0) > 8 && rectsIntersect(selRect, br)) selectedIdx.push(i);
        }});
        if (selectRectEl) {{ selectRectEl.remove(); selectRectEl = null; }}
        markGroupSelection(gd);
      }} else if (mode === 'move') {{
        groupOverlay.classList.remove('moving');
        setTimeout(function() {{ savePositions(gd); markGroupSelection(gd); }}, 120);
      }}
      mode = null; bases = [];
    }}, true);

    if (groupDefault) setGroupMode(true);
  }}
  function initWhenReady(tries) {{
    const gd = document.getElementById(gdId);
    if (!gd || !window.Plotly || !gd.layout) {{
      if (tries > 0) setTimeout(function() {{ initWhenReady(tries - 1); }}, 120);
      return;
    }}
    try {{
      applySavedPositions(gd);
      if (lockEnabled) {{
        try {{ Plotly.relayout(gd, {{'dragmode': false}}); }} catch(e) {{}}
      }}
      if (dragEnabled && persistEnabled && !lockEnabled) {{
        gd.on('plotly_relayout', function(ev) {{
          const keys = Object.keys(ev || {{}});
          const changed = keys.some(function(k) {{
            return k.indexOf('annotations[') === 0 || k.indexOf('shapes[') === 0 || new RegExp('^[xy]axis[0-9]*[.]range').test(k) || new RegExp('^[xy]axis[0-9]*[.]autorange').test(k) || k === 'dragmode';
          }});
          if (changed && !lockEnabled) setTimeout(function() {{ savePositions(gd); }}, 80);
        }});
        gd.addEventListener('mouseup', function() {{ setTimeout(function() {{ savePositions(gd); }}, 220); }});
        gd.addEventListener('touchend', function() {{ setTimeout(function() {{ savePositions(gd); }}, 260); }});
      }}
      if (resetBtn) {{
        resetBtn.onclick = function() {{
          try {{ localStorage.removeItem(storageKey); }} catch(e) {{}}
          setStatus('초기화됨');
          setTimeout(function() {{ window.location.reload(); }}, 250);
        }};
      }}
      setupGroupMove(gd);
      window.addEventListener('resize', function() {{ try {{ Plotly.Plots.resize(gd); }} catch(e) {{}} }});
    }} catch(e) {{
      console.warn('persistent annotation init failed', e);
    }}
  }}
  initWhenReady(80);
}})();
</script>
"""
        return components.html(html_doc, height=height, scrolling=False)
    except Exception as e:
        st.caption(f"박스 위치 저장형 차트 렌더링 실패 → 기본 차트로 대체: {e}")
        return st.plotly_chart(fig, use_container_width=use_container_width, config=DRAGGABLE_CHART_CONFIG if _chart_box_drag_enabled() else STATIC_CHART_CONFIG, **kwargs)


def render_draggable_plotly_chart(fig, use_container_width: bool = True, chart_key: Optional[str] = None, **kwargs):
    """모든 Plotly 차트를 이 함수로 출력하면 박스/풍선을 마우스로 이동하고 위치를 저장할 수 있습니다."""
    try:
        # 위치 저장/복원 또는 전체 고정이 켜져 있으면 HTML 컴포넌트 렌더러를 사용해야
        # 브라우저 localStorage의 박스 좌표와 차트 확대/축소 범위를 적용할 수 있습니다.
        if _chart_box_persist_enabled() or _chart_position_lock_enabled() or _chart_group_select_enabled():
            return render_persistent_draggable_plotly_chart(fig, chart_key=chart_key, use_container_width=use_container_width, **kwargs)
        if _chart_box_drag_enabled():
            fig = prepare_draggable_annotations(fig)
            cfg = dict(DRAGGABLE_CHART_CONFIG)
            cfg["scrollZoom"] = _chart_scroll_zoom_enabled()
            return st.plotly_chart(fig, use_container_width=use_container_width, config=cfg, **kwargs)
        cfg = dict(STATIC_CHART_CONFIG)
        cfg["scrollZoom"] = _chart_scroll_zoom_enabled()
        return st.plotly_chart(fig, use_container_width=use_container_width, config=cfg, **kwargs)
    except TypeError:
        return st.plotly_chart(fig, use_container_width=use_container_width, **kwargs)


def clear_all_saved_chart_box_positions():
    """브라우저 localStorage에 저장된 모든 차트 박스 위치를 삭제합니다."""
    try:
        import streamlit.components.v1 as components
        components.html(
            """
<script>
(function(){
  try {
    Object.keys(localStorage).forEach(function(k){
      if (k.indexOf('qt_annpos_v2::') === 0 || k.indexOf('qt_annpos_v3::') === 0 || k.indexOf('qt_annpos_v4::') === 0 || k.indexOf('qt_annpos_v5::') === 0 || k.indexOf('qt_annpos_v6::') === 0 || k.indexOf('qt_annpos_v7::') === 0 || k.indexOf('qt_annpos_v8::') === 0 || k.indexOf('qt_annpos_v9::') === 0 || k.indexOf('qt_annpos_v10::') === 0 || k.indexOf('qt_annpos_v11::') === 0 || k.indexOf('qt_annpos_v12::') === 0 || k.indexOf('qt_annpos_v13::') === 0 || k.indexOf('qt_annpos_v14::') === 0 || k.indexOf('qt_annpos_v15::') === 0 || k.indexOf('qt_annpos_v16::') === 0 || k.indexOf('qt_annpos_v17::') === 0 || k.indexOf('qt_annpos_v18::') === 0 || k.indexOf('qt_annpos_v19::') === 0 || k.indexOf('qt_annpos_v20::') === 0 || k.indexOf('qt_annpos_v21::') === 0 || k.indexOf('qt_annpos_v22::') === 0 || k.indexOf('qt_annpos_v23::') === 0 || k.indexOf('qt_annpos_v24::') === 0 || k.indexOf('qt_annpos_v25::') === 0 || k.indexOf('qt_annpos_v26::') === 0 || k.indexOf('qt_annpos_v27::') === 0 || k.indexOf('qt_annpos_v28::') === 0 || k.indexOf('qt_annpos_v29::') === 0 || k.indexOf('qt_annpos_v30::') === 0 || k.indexOf('qt_annpos_v31::') === 0 || k.indexOf('qt_annpos_v32::') === 0 || k.indexOf('qt_annpos_v33::') === 0 || k.indexOf('qt_annpos_v34::') === 0 || k.indexOf('qt_annpos_v35::') === 0) localStorage.removeItem(k);
    });
  } catch(e) {}
})();
</script>
""",
            height=0,
            scrolling=False,
        )
    except Exception:
        pass


def safe_pkg_version(name: str) -> str:
    try:
        return pkg_version(name)
    except PackageNotFoundError:
        return 'not-installed'
    except Exception:
        return 'unknown'

def build_test_mode_report(raw_data: pd.DataFrame, df: pd.DataFrame, ind: Dict, scanner_df: pd.DataFrame) -> Dict:
    checks = []
    checks.append({'카테고리': '환경', '항목': 'Streamlit', '상태': '정상' if safe_pkg_version('streamlit') != 'not-installed' else '오류', '세부내용': safe_pkg_version('streamlit')})
    checks.append({'카테고리': '환경', '항목': 'Plotly', '상태': '정상' if safe_pkg_version('plotly') != 'not-installed' else '오류', '세부내용': safe_pkg_version('plotly')})
    checks.append({'카테고리': '환경', '항목': 'yfinance', '상태': '정상' if safe_pkg_version('yfinance') != 'not-installed' else '오류', '세부내용': safe_pkg_version('yfinance')})
    checks.append({'카테고리': '파일', '항목': 'watchlist.json', '상태': '정상' if WATCHLIST_FILE.exists() else '경고', '세부내용': str(WATCHLIST_FILE)})
    checks.append({'카테고리': '파일', '항목': 'user_settings.json', '상태': '정상' if SETTINGS_FILE.exists() else '경고', '세부내용': str(SETTINGS_FILE)})
    checks.append({'카테고리': '파일', '항목': 'charts export dir', '상태': '정상' if CHARTS_DIR.exists() else '오류', '세부내용': str(CHARTS_DIR)})
    checks.append({'카테고리': '파일', '항목': 'reports export dir', '상태': '정상' if REPORTS_DIR.exists() else '오류', '세부내용': str(REPORTS_DIR)})
    checks.append({'카테고리': '데이터', '항목': '원시 데이터', '상태': '정상' if raw_data is not None and not raw_data.empty else '오류', '세부내용': f"rows={len(raw_data) if raw_data is not None else 0}"})
    checks.append({'카테고리': '데이터', '항목': '분석 데이터', '상태': '정상' if df is not None and len(df) >= 40 else '경고', '세부내용': f"rows={len(df) if df is not None else 0}"})
    checks.append({'카테고리': '지표', '항목': 'RSI/ATR/MACD', '상태': '정상' if all(k in ind for k in ['rsi', 'atr', 'macd']) else '오류', '세부내용': '핵심 지표 생성 여부'})
    checks.append({'카테고리': '스캐너', '항목': 'scanner_results', '상태': '정상' if scanner_df is not None else '경고', '세부내용': f"rows={len(scanner_df) if scanner_df is not None and not scanner_df.empty else 0}"})
    summary = {'ok': sum(1 for c in checks if c['상태'] == '정상'), 'warn': sum(1 for c in checks if c['상태'] == '경고'), 'err': sum(1 for c in checks if c['상태'] == '오류')}
    return {'checks': pd.DataFrame(checks), 'summary': summary}

# ══════════════════════════════════════════════════════════════════════
# 글로벌 CSS
# ══════════════════════════════════════════════════════════════════════

CSS = f"""
<style>
/* 외부 웹폰트 @import 제거: 초기 로딩 속도 개선. 시스템 폰트 스택 사용 */
#MainMenu, footer, [data-testid="stToolbar"], #stDecoration {{ display:none !important; }}
/* 사이드바가 접혔을 때 복구 버튼이 사라지지 않도록 header 전체는 숨기지 않습니다. */
header[data-testid="stHeader"] {{
    background: transparent !important;
    height: 2.25rem !important;
}}
header[data-testid="stHeader"] * {{
    color: {P['txt']} !important;
}}
html, body, .stApp {{
    background:{P['bg_base']} !important;
    color:{P['txt']} !important;
    font-family:{FONT_UI} !important;
    letter-spacing:-0.01em !important;
}}
.block-container {{
    padding-top:0.35rem !important;
    padding-bottom:12rem !important; /* 하단 스크롤이 끝까지 시원하게 내려가도록 패딩 대폭 확장 */
    max-width:100% !important;
}}
[data-testid="stVerticalBlock"] {{ gap:0.35rem !important; }}
[data-testid="stHorizontalBlock"] {{ gap:0.4rem !important; }}
.stMarkdown {{ margin-bottom:0 !important; }}
.stMarkdown p {{ margin-bottom:0.15rem !important; line-height:1.55 !important; }}
h1,h2,h3,h4,h5,h6 {{
    font-family:{FONT_UI} !important;
    padding-top:0.25rem !important;
    margin-bottom:0.15rem !important;
    line-height:1.3 !important;
}}
section[data-testid="stSidebar"] {{
    background:{P['bg_side']} !important;
    border-right:1px solid {P['border2']} !important;
}}
/* Streamlit 기본 사이드바 동작을 방해하지 않습니다. 접힘/펼침 버튼은 기본 header에서 표시됩니다. */
[data-testid="stSidebarCollapsedControl"],
button[data-testid="stSidebarCollapsedControl"] {{
    visibility:visible !important;
    opacity:1 !important;
    z-index:999999 !important;
}}
section[data-testid="stSidebar"] > div {{ padding-top:0.5rem !important; }}
section[data-testid="stSidebar"] * {{ color:{P['txt']} !important; }}
section[data-testid="stSidebar"] input,
section[data-testid="stSidebar"] textarea,
section[data-testid="stSidebar"] [data-baseweb="input"] input {{
    background:rgba(248,252,255,0.98) !important;
    color:#000 !important;
    -webkit-text-fill-color:#000 !important;
    font-weight:700 !important;
    border-radius:8px !important;
}}
section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
    background:rgba(248,252,255,0.98) !important; color:#000 !important;
}}
section[data-testid="stSidebar"] div[data-baseweb="select"] * {{
    color:#000 !important; -webkit-text-fill-color:#000 !important; font-weight:700 !important;
}}
section[data-testid="stSidebar"] [data-baseweb="select"] span,
section[data-testid="stSidebar"] [data-baseweb="select"] input {{
    color:#000 !important; -webkit-text-fill-color:#000 !important;
}}
section[data-testid="stSidebar"] .stButton button {{
    background:linear-gradient(135deg,#1a3a5c 0%,#0f2340 100%) !important;
    color:#e9f4ff !important;
    border:1px solid rgba(99,179,237,0.35) !important;
    border-radius:8px !important;
    font-family:{FONT_UI} !important;
    font-weight:700 !important;
}}
section[data-testid="stSidebar"] .stButton button[kind="primary"] {{
    background:linear-gradient(135deg,#0ea5e9 0%,#0284c7 100%) !important;
    border:none !important;
}}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{ gap:0.3rem !important; }}
section[data-testid="stSidebar"] hr {{ margin:0.2rem 0 !important; }}
div[data-testid="stMainBlockContainer"] .stButton button,
div[data-testid="stMainBlockContainer"] .stDownloadButton button,
.main .stButton button,
.main .stDownloadButton button,
div[data-testid="stDownloadButton"] button,
div[data-testid="stBaseButton-secondary"],
button[data-testid="stBaseButton-secondary"] {{
    background:linear-gradient(135deg,#152c4a 0%,#0d1d36 100%) !important;
    color:#dceaff !important;
    border:1px solid rgba(99,179,237,0.40) !important;
    border-radius:9px !important;
    font-family:{FONT_UI} !important;
    font-weight:700 !important;
    font-size:clamp(0.68rem,0.55rem+0.4vw,0.84rem) !important;
    white-space:normal !important;
    line-height:1.3 !important;
    padding:0.4rem 0.6rem !important;
    transition:all 0.15s ease;
}}
div[data-testid="stMainBlockContainer"] .stButton button:hover,
div[data-testid="stMainBlockContainer"] .stDownloadButton button:hover,
div[data-testid="stDownloadButton"] button:hover {{
    border-color:{P['accent']} !important;
    box-shadow:0 0 0 1px rgba(99,179,237,0.35),0 4px 14px rgba(14,165,233,0.18) !important;
    color:#ffffff !important;
}}
div[data-testid="stDownloadButton"] button *,
div[data-testid="stMainBlockContainer"] .stButton button * {{ color:#dceaff !important; }}
div[data-testid="stMetric"] {{
    background:linear-gradient(145deg,{P['bg_card']} 0%,{P['bg_panel']} 100%) !important;
    border:1px solid {P['border1']} !important;
    border-radius:11px !important;
    padding:0.55rem 0.7rem !important;
    overflow:visible !important;
    min-width:0 !important;
    box-shadow:0 2px 12px rgba(0,0,0,0.25) !important;
}}
[data-testid="stMetric"] * {{ color:{P['txt']} !important; }}
div[data-testid="stMetricValue"] {{
    font-size:clamp(0.92rem,0.55rem+1.0vw,1.5rem) !important;
    line-height:1.2 !important;
    white-space:normal !important;
    overflow:visible !important;
    word-break:keep-all !important;
    overflow-wrap:anywhere !important;
    font-weight:800 !important;
}}
div[data-testid="stMetricLabel"] {{
    font-size:clamp(0.64rem,0.5rem+0.3vw,0.8rem) !important;
    white-space:normal !important; overflow:visible !important;
    margin-bottom:0.1rem !important;
}}
div[data-testid="stTabs"] button[role="tab"] {{
    font-family:{FONT_UI} !important;
    font-size:clamp(0.7rem,0.6rem+0.22vw,0.85rem) !important;
    color:{P['txt2']} !important;
    padding:0.4rem 0.55rem !important;
}}
div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
    color:{P['accent']} !important;
    border-bottom-color:{P['accent']} !important;
    font-weight:800 !important;
}}
.hero {{
    background:linear-gradient(135deg,{P['bg_panel']} 0%,{P['bg_card']} 50%,rgba(20,36,64,0.95) 100%) !important;
    border:1px solid {P['border2']} !important;
    border-radius:14px !important;
    padding:0.7rem 1rem !important;
    margin-bottom:0.5rem !important;
    box-shadow:0 4px 22px rgba(0,0,0,0.35) !important;
}}
.hero-title {{
    font-size:clamp(1.0rem,0.85rem+0.7vw,1.4rem) !important;
    font-weight:800 !important;
    color:{P['accent']} !important;
    letter-spacing:-0.02em !important;
}}
.hero-sub {{
    font-size:clamp(0.75rem,0.7rem+0.2vw,0.88rem) !important;
    color:{P['txt2']} !important;
    margin-top:0.15rem !important;
    line-height:1.5 !important;
}}
div[data-testid="stVerticalBlockBorderWrapper"] {{
    background:linear-gradient(145deg,{P['bg_card']} 0%,{P['bg_panel']} 100%) !important;
    border:1px solid {P['border1']} !important;
    border-radius:12px !important;
    box-shadow:0 2px 12px rgba(0,0,0,0.22) !important;
    padding:0.6rem 0.75rem !important;
}}
div[data-testid="stAlert"] {{
    border-radius:10px !important;
    border:1px solid {P['border1']} !important;
    background:{P['bg_card']} !important;
    color:{P['txt']} !important;
    padding:0.5rem 0.7rem !important;
    margin-top:0.15rem !important;
}}
div[data-testid="stAlert"] * {{
    color:{P['txt']} !important; -webkit-text-fill-color:{P['txt']} !important;
}}
@media (max-width:640px) {{
    div[data-testid="stTabs"] [data-baseweb="tab-list"] {{
        overflow-x:auto !important; flex-wrap:nowrap !important;
        -webkit-overflow-scrolling:touch; scrollbar-width:none;
    }}
    div[data-testid="stTabs"] button[role="tab"] {{
        flex:0 0 auto !important;
        font-size:0.72rem !important;
        padding:0.45rem 0.5rem !important;
        min-height:2.4rem !important;
    }}
    section[data-testid="stSidebar"] {{ min-width:82vw !important; max-width:86vw !important; }}
}}
/* ── Plotly 차트 하단 여백 (차트 간 이격) ── */
.js-plotly-plot, .stPlotlyChart {{
    margin-bottom: 2.5rem !important;
}}
/* ── st.success/warning/error 텍스트 가시성 ── */
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div,
[data-testid="stAlert"] * {{
    color:{P['txt']} !important;
    -webkit-text-fill-color:{P['txt']} !important;
}}
.st-emotion-cache-1kyxreq p,
.st-emotion-cache-1kyxreq span {{
    color:{P['txt']} !important;
    -webkit-text-fill-color:{P['txt']} !important;
}}
/* ── 팝오버 도움말 버튼 다크 테마 ── */
[data-baseweb="popover"] button {{
    background: rgba(99,179,237,0.15) !important;
    color:{P['accent']} !important;
    border: 1px solid rgba(99,179,237,0.30) !important;
    border-radius: 50% !important;
    font-size: 0.65rem !important;
    font-weight: 800 !important;
    min-width: 1.3rem !important;
    width: 1.3rem !important;
    height: 1.3rem !important;
    padding: 0 !important;
    line-height: 1.3rem !important;
}}
[data-baseweb="popover"] {{
    background:{P['bg_elev']} !important;
    border: 1px solid {P['border2']} !important;
    border-radius: 10px !important;
    color:{P['txt']} !important;
}}
[data-baseweb="popover"] * {{
    color:{P['txt']} !important;
    -webkit-text-fill-color:{P['txt']} !important;
}}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

# ── 2026 UI/UX 디자인 최적화 패치 ──
# 전체 글자 크기, 카드 간격, 탭/버튼 스타일을 정돈하고 외부 폰트 의존성을 줄여 로딩을 개선합니다.
st.markdown(f"""
<style>
:root {{
    --qt-bg: {P['bg_base']};
    --qt-card: {P['bg_card']};
    --qt-panel: {P['bg_panel']};
    --qt-border: {P['border2']};
    --qt-text: {P['txt']};
    --qt-muted: {P['txt2']};
    --qt-accent: {P['accent']};
}}
html, body, .stApp {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Malgun Gothic", "Apple SD Gothic Neo", Arial, sans-serif !important;
    font-size: 15px !important;
    text-rendering: optimizeLegibility !important;
    -webkit-font-smoothing: antialiased !important;
}}
.block-container {{
    padding-top: 0.6rem !important;
    padding-left: 1.25rem !important;
    padding-right: 1.25rem !important;
}}
h1 {{font-size: clamp(1.55rem, 1.2rem + 0.9vw, 2.15rem) !important; font-weight: 850 !important;}}
h2 {{font-size: clamp(1.35rem, 1.05rem + 0.65vw, 1.75rem) !important; font-weight: 820 !important;}}
h3 {{font-size: clamp(1.16rem, 0.98rem + 0.45vw, 1.42rem) !important; font-weight: 800 !important;}}
h4, .stMarkdown h4 {{font-size: clamp(1.02rem, 0.92rem + 0.3vw, 1.22rem) !important; font-weight: 780 !important;}}
.stMarkdown p, .stCaptionContainer, label, [data-testid="stWidgetLabel"] {{
    font-size: 0.92rem !important;
    line-height: 1.55 !important;
}}
.hero {{
    border-radius: 18px !important;
    padding: 1.0rem 1.2rem !important;
    background: radial-gradient(circle at 15% 0%, rgba(99,179,237,0.14), transparent 38%), linear-gradient(135deg,#0b1528 0%,#0d1830 55%,#111d34 100%) !important;
    box-shadow: 0 10px 30px rgba(0,0,0,0.28) !important;
}}
.hero-title {{font-size: clamp(1.05rem, 0.9rem + 0.65vw, 1.55rem) !important;}}
.hero-sub {{font-size: 0.92rem !important; color: var(--qt-muted) !important;}}
div[data-testid="stVerticalBlockBorderWrapper"] {{
    border-radius: 16px !important;
    border: 1px solid rgba(99,179,237,0.13) !important;
    box-shadow: 0 8px 24px rgba(0,0,0,0.20) !important;
}}
[data-testid="stMetric"] {{border-radius: 14px !important;}}
div[data-testid="stMetricValue"] {{font-size: clamp(1.05rem, 0.75rem + 1vw, 1.75rem) !important;}}
div[data-testid="stTabs"] button[role="tab"] {{
    font-size: 0.88rem !important;
    font-weight: 750 !important;
    border-radius: 10px 10px 0 0 !important;
    margin-right: 0.15rem !important;
}}
div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
    background: rgba(99,179,237,0.10) !important;
}}
section[data-testid="stSidebar"] {{
    box-shadow: 8px 0 26px rgba(0,0,0,0.22) !important;
}}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {{font-size: 1.02rem !important;}}
section[data-testid="stSidebar"] label {{font-size: 0.88rem !important; font-weight: 700 !important;}}
section[data-testid="stSidebar"] input,
section[data-testid="stSidebar"] textarea {{font-size: 0.92rem !important;}}
.stPlotlyChart {{
    border-radius: 16px !important;
    overflow: hidden !important;
    border: 1px solid rgba(99,179,237,0.08) !important;
}}
button {{font-weight: 760 !important;}}
[data-testid="stAlert"] {{border-radius: 14px !important;}}

/* 전체 카드/메뉴 가독성 업그레이드: 기업분석 카드 수준으로 통일 */
div[data-testid="stVerticalBlockBorderWrapper"] .stMarkdown,
div[data-testid="stVerticalBlockBorderWrapper"] .stMarkdown p,
div[data-testid="stVerticalBlockBorderWrapper"] span,
div[data-testid="stVerticalBlockBorderWrapper"] label {{
    font-size: 1.02rem !important;
    line-height: 1.50 !important;
}}
div[data-testid="stVerticalBlockBorderWrapper"] strong,
div[data-testid="stVerticalBlockBorderWrapper"] b {{
    font-size: 1.04rem !important;
    font-weight: 850 !important;
    color: {P['txt']} !important;
}}
div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMarkdownContainer"] p:first-child {{
    color: {P['txt2']} !important;
    font-weight: 760 !important;
}}
.st-emotion-cache-1wivap2,
.st-emotion-cache-ocqkz7,
.st-emotion-cache-1r6slb0 {{
    line-height: 1.45 !important;
}}
/* 카드 안 큰 값 */
div[data-testid="stVerticalBlockBorderWrapper"] h3,
div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stMetricValue"] {{
    font-size: clamp(1.25rem, 0.9rem + 0.95vw, 2.05rem) !important;
    line-height: 1.18 !important;
    word-break: keep-all !important;
    overflow-wrap: anywhere !important;
}}
/* 데이터프레임/익스팬더 흰 배경 글자 문제 보정 */
div[data-testid="stExpander"] details,
div[data-testid="stExpander"] summary {{
    background: {P['bg_card']} !important;
    color: {P['txt']} !important;
    border-color: {P['border1']} !important;
}}
div[data-testid="stExpander"] * {{
    color: {P['txt']} !important;
    -webkit-text-fill-color: {P['txt']} !important;
}}
div[data-testid="stDataFrame"] * {{
    font-size: 0.94rem !important;
}}

@media (max-width: 900px) {{
    .block-container {{padding-left: 0.65rem !important; padding-right: 0.65rem !important;}}
    html, body, .stApp {{font-size: 14px !important;}}
}}
</style>
""", unsafe_allow_html=True)

# ── 도움말 Popover 버튼/본문 가시성 보정 ──
# Streamlit 버전에 따라 popover trigger/button과 popover body DOM이 달라질 수 있어
# data-testid + baseweb selector를 함께 강하게 오버라이드합니다.
st.markdown(f"""
<style>
/* 물음표 도움말 버튼: 흰 배경 방지 */
div[data-testid="stPopover"] button,
div[data-testid="stPopover"] button[kind="secondary"],
div[data-testid="stPopover"] button[data-testid="stBaseButton-secondary"],
button[aria-haspopup="dialog"],
button[aria-haspopup="true"] {{
    background: linear-gradient(135deg, #0b1628 0%, #07101f 100%) !important;
    color: {P['accent']} !important;
    -webkit-text-fill-color: {P['accent']} !important;
    border: 1px solid rgba(99,179,237,0.55) !important;
    border-radius: 999px !important;
    box-shadow: 0 0 0 1px rgba(99,179,237,0.12), 0 2px 8px rgba(0,0,0,0.35) !important;
    font-weight: 900 !important;
}}

div[data-testid="stPopover"] button:hover,
button[aria-haspopup="dialog"]:hover,
button[aria-haspopup="true"]:hover {{
    background: linear-gradient(135deg, #10233d 0%, #0a172b 100%) !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border-color: {P['accent']} !important;
}}

/* Popover 본문: 흰 바탕/흰 글씨 문제 해결 */
div[data-baseweb="popover"],
div[data-baseweb="popover"] > div,
div[data-testid="stPopoverBody"],
div[data-testid="stPopoverBody"] > div {{
    background: {P['bg_elev']} !important;
    color: {P['txt']} !important;
    -webkit-text-fill-color: {P['txt']} !important;
    border: 1px solid {P['border2']} !important;
    border-radius: 12px !important;
    box-shadow: 0 10px 30px rgba(0,0,0,0.55) !important;
}}

div[data-baseweb="popover"] *,
div[data-testid="stPopoverBody"] *,
div[data-baseweb="popover"] p,
div[data-baseweb="popover"] span,
div[data-baseweb="popover"] div,
div[data-testid="stPopoverBody"] p,
div[data-testid="stPopoverBody"] span,
div[data-testid="stPopoverBody"] div {{
    color: {P['txt']} !important;
    -webkit-text-fill-color: {P['txt']} !important;
    background-color: transparent !important;
}}

/* Popover 안의 현재값/코드/입력류가 흰 박스로 뜨는 경우 대비 */
div[data-baseweb="popover"] input,
div[data-baseweb="popover"] textarea,
div[data-baseweb="popover"] code,
div[data-baseweb="popover"] pre,
div[data-testid="stPopoverBody"] input,
div[data-testid="stPopoverBody"] textarea,
div[data-testid="stPopoverBody"] code,
div[data-testid="stPopoverBody"] pre {{
    background: {P['bg_card']} !important;
    color: {P['txt']} !important;
    -webkit-text-fill-color: {P['txt']} !important;
    border: 1px solid {P['border2']} !important;
    border-radius: 8px !important;
}}

/* Popover 제목/강조 문구 */
div[data-baseweb="popover"] strong,
div[data-testid="stPopoverBody"] strong {{
    color: {P['accent']} !important;
    -webkit-text-fill-color: {P['accent']} !important;
}}
</style>
""", unsafe_allow_html=True)

st.markdown('<style>section[data-testid="stMain"] input,section[data-testid="stMain"] textarea{background:#fff!important;color:#000!important;-webkit-text-fill-color:#000!important;font-weight:700!important}[data-testid="stDataFrame"]{background:#0d1628!important}[data-testid="stDataFrame"] td,[data-testid="stDataFrame"] [role="gridcell"]{background:#0d1628!important;color:#e2ecf8!important}[data-testid="stDataFrame"] th{background:#111e30!important;color:#63b3ed!important}</style>', unsafe_allow_html=True)

# 위의 일반 input 스타일보다 뒤에서 한 번 더 적용하여 popover 도움말을 최종 다크 테마로 고정합니다.
# ── 사이드바 강제 복구 CSS ──
# Streamlit/브라우저가 sidebar collapsed 상태를 기억하면 왼쪽 공간만 남고 내용이 사라지는 경우가 있어
# sidebar와 내부 content의 transform/visibility를 최종 CSS로 복구합니다.
st.markdown(f"""
<style>
section[data-testid="stSidebar"] {{
    display: block !important;
    visibility: visible !important;
    opacity: 1 !important;
    transform: translateX(0px) !important;
    margin-left: 0 !important;
    left: 0 !important;
    width: 21.5rem !important;
    min-width: 21.5rem !important;
    max-width: 21.5rem !important;
    z-index: 10000 !important;
    background: {P['bg_side']} !important;
    border-right: 1px solid {P['border2']} !important;
}}
section[data-testid="stSidebar"] > div,
div[data-testid="stSidebarContent"],
div[data-testid="stSidebarUserContent"] {{
    display: block !important;
    visibility: visible !important;
    opacity: 1 !important;
    transform: translateX(0px) !important;
    margin-left: 0 !important;
    left: 0 !important;
    width: 100% !important;
}}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"],
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
    display: block !important;
    visibility: visible !important;
    opacity: 1 !important;
}}
[data-testid="stSidebarCollapsedControl"],
button[data-testid="stSidebarCollapsedControl"] {{
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
    z-index: 100000 !important;
}}
@media (max-width: 900px) {{
    section[data-testid="stSidebar"] {{
        width: 86vw !important;
        min-width: 82vw !important;
        max-width: 88vw !important;
    }}
}}
</style>
""", unsafe_allow_html=True)

st.markdown(f"""
<style>
div[data-testid="stPopover"] button,
div[data-testid="stPopover"] button[kind="secondary"],
div[data-testid="stPopover"] button[data-testid="stBaseButton-secondary"],
button[aria-haspopup="dialog"],
button[aria-haspopup="true"] {{
    background: linear-gradient(135deg, #0b1628 0%, #07101f 100%) !important;
    color: {P['accent']} !important;
    -webkit-text-fill-color: {P['accent']} !important;
    border: 1px solid rgba(99,179,237,0.55) !important;
    border-radius: 999px !important;
    box-shadow: 0 0 0 1px rgba(99,179,237,0.12), 0 2px 8px rgba(0,0,0,0.35) !important;
    font-weight: 900 !important;
}}
div[data-baseweb="popover"],
div[data-baseweb="popover"] > div,
div[data-testid="stPopoverBody"],
div[data-testid="stPopoverBody"] > div {{
    background: {P['bg_elev']} !important;
    color: {P['txt']} !important;
    -webkit-text-fill-color: {P['txt']} !important;
    border: 1px solid {P['border2']} !important;
    border-radius: 12px !important;
    box-shadow: 0 10px 30px rgba(0,0,0,0.55) !important;
}}
div[data-baseweb="popover"] *,
div[data-testid="stPopoverBody"] * {{
    color: {P['txt']} !important;
    -webkit-text-fill-color: {P['txt']} !important;
    background-color: transparent !important;
}}
div[data-baseweb="popover"] input,
div[data-baseweb="popover"] textarea,
div[data-baseweb="popover"] code,
div[data-baseweb="popover"] pre,
div[data-testid="stPopoverBody"] input,
div[data-testid="stPopoverBody"] textarea,
div[data-testid="stPopoverBody"] code,
div[data-testid="stPopoverBody"] pre {{
    background: {P['bg_card']} !important;
    color: {P['txt']} !important;
    -webkit-text-fill-color: {P['txt']} !important;
    border: 1px solid {P['border2']} !important;
    border-radius: 8px !important;
}}
div[data-baseweb="popover"] strong,
div[data-testid="stPopoverBody"] strong {{
    color: {P['accent']} !important;
    -webkit-text-fill-color: {P['accent']} !important;
}}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════
# SESSION
# ══════════════════════════════════════════════════════════════════════

for key, default in [
    ("raw_data", pd.DataFrame()),
    ("meta", {}),
    ("last_query_key", None),
    ("portfolio", None),
    ("scanner_results", pd.DataFrame()),
    ("scanner_meta", {}),
]:
    if key not in st.session_state:
        st.session_state[key] = default

if st.session_state.get("portfolio") is None:
    st.session_state.portfolio = load_portfolio_file()

if "price_alerts" not in st.session_state:
    st.session_state.price_alerts = load_price_alerts()

# ══════════════════════════════════════════════════════════════════════
# BASIC UTILS
# ══════════════════════════════════════════════════════════════════════

def safe_float(x, default=np.nan) -> float:
    try:
        v = float(x)
        return v if np.isfinite(v) else default
    except Exception:
        return default

def fmt_price(x: float) -> str:
    if x is None or not np.isfinite(x):
        return "N/A"
    try:
        import streamlit as st
        is_kr = st.session_state.get("is_kr", True)
        convert_us_to_krw = st.session_state.get("convert_us_to_krw", True)
        rate = st.session_state.get("usd_krw_rate", 1.0)
    except Exception:
        is_kr = True
        convert_us_to_krw = True
        rate = 1.0

    if not is_kr:
        if convert_us_to_krw and rate > 1.0:
            return f"{x:,.2f}$ ({x * rate:,.0f}원)"
        else:
            return f"{x:,.2f}"
    else:
        return f"{x:,.0f}"

def fmt_pct(x: float) -> str:
    if x is None or not np.isfinite(x):
        return "N/A"
    return f"{x:+.2f}%"

def is_korean_text(text: str) -> bool:
    return any("가" <= c <= "힣" for c in str(text))

def abbreviate_num(x) -> str:
    try:
        x = float(x)
    except Exception:
        return str(x)
    if not np.isfinite(x):
        return "N/A"
    ax = abs(x)
    sign = "-" if x < 0 else ""
    if ax >= 1e12: return f"{sign}{ax/1e12:.2f}T"
    if ax >= 1e9: return f"{sign}{ax/1e9:.2f}B"
    if ax >= 1e6: return f"{sign}{ax/1e6:.2f}M"
    if ax >= 1e3: return f"{sign}{ax/1e3:.1f}K"
    return f"{x:.2f}"

KR_NAME_TO_CODE = {
    "삼성전자": "005930", "삼성전자우": "005935",
    "SK하이닉스": "000660", "sk하이닉스": "000660",
    "현대차": "005380", "현대자동차": "005380",
    "기아": "000270", "셀트리온": "068270",
    "카카오": "035720", "네이버": "035420", "NAVER": "035420",
    "포스코홀딩스": "005490", "POSCO홀딩스": "005490",
    "LG화학": "051910", "LG에너지솔루션": "373220",
    "삼성바이오로직스": "207940", "현대모비스": "012330",
    "삼성SDI": "006400", "KB금융": "105560", "신한지주": "055550",
    "하나금융지주": "086790", "카카오뱅크": "323410",
    "두산에너빌리티": "034020", "HD현대중공업": "329180",
    "한국전력": "015760", "KT": "030200", "SK텔레콤": "017670",
    "LG전자": "066570", "HMM": "011200", "셀트리온헬스케어": "091990",
}

GLOBAL_NAME_TO_TICKER = {
    "애플": "AAPL", "APPLE": "AAPL", "애플컴퓨터": "AAPL",
    "마이크로소프트": "MSFT", "마소": "MSFT", "MS": "MSFT",
    "구글": "GOOGL", "알파벳": "GOOGL", "GOOGLE": "GOOGL",
    "아마존": "AMZN", "AMAZON": "AMZN",
    "메타": "META", "페이스북": "META", "FACEBOOK": "META",
    "테슬라": "TSLA", "TESLA": "TSLA",
    "엔비디아": "NVDA", "NVIDIA": "NVDA",
    "넷플릭스": "NFLX", "NETFLIX": "NFLX",
    "테크니컬": "TSM", "TSMC": "TSM", "대만반도체": "TSM",
    "AMD": "AMD", "인텔": "INTC", "INTEL": "INTC",
    "비트코인": "BTC-USD", "BITCOIN": "BTC-USD", "BTC": "BTC-USD",
    "이더리움": "ETH-USD", "ETHEREUM": "ETH-USD", "ETH": "ETH-USD",
    "바이낸스코인": "BNB-USD", "BNB": "BNB-USD",
    "리플": "XRP-USD", "RIPPLE": "XRP-USD", "XRP": "XRP-USD",
    "솔라나": "SOL-USD", "SOLANA": "SOL-USD", "SOL": "SOL-USD",
    "카르다노": "ADA-USD", "ADA": "ADA-USD",
    "도지코인": "DOGE-USD", "DOGE": "DOGE-USD",
    "아이온큐": "IONQ", "IONQ": "IONQ",
    "팔란티어": "PLTR", "PLTR": "PLTR", "팔란": "PLTR",
    "브로드컴": "AVGO", "AVGO": "AVGO",
    "릴리": "LLY", "일라이릴리": "LLY", "LLY": "LLY",
    "코인베이스": "COIN", "COIN": "COIN",
    "슈퍼마이크로": "SMCI", "SMCI": "SMCI",
}

@st.cache_data(show_spinner=False, ttl=3600)
def load_krx_stocks() -> pd.DataFrame:
    if not FDR_AVAILABLE:
        return pd.DataFrame()
    for market in ["KRX", "KOSPI", "KOSDAQ"]:
        try:
            df = fdr.StockListing(market)
            if df is not None and not df.empty:
                if "Market" not in df.columns:
                    df["Market"] = market
                df["Code"] = df["Code"].astype(str).str.zfill(6)
                return df
        except Exception:
            continue
    frames = []
    for market in ["KOSPI", "KOSDAQ"]:
        try:
            df = fdr.StockListing(market)
            if df is not None and not df.empty:
                df["Market"] = market
                df["Code"] = df["Code"].astype(str).str.zfill(6)
                frames.append(df)
        except Exception:
            continue
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

def resolve_kr_candidates(code: str, market: str = "") -> List[str]:
    mk = str(market).upper()
    if "KOSDAQ" in mk:
        return [f"{code}.KQ", f"{code}.KS"]
    if "KOSPI" in mk:
        return [f"{code}.KS", f"{code}.KQ"]
    return [f"{code}.KS", f"{code}.KQ"]

def normalize_price_cols(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if isinstance(out.columns, pd.MultiIndex):
        out.columns = out.columns.get_level_values(0)
    out.columns = [str(c).strip() for c in out.columns]
    out = out.rename(columns={
        "Adj Close": "AdjClose", "adj close": "AdjClose",
        "open": "Open", "high": "High", "low": "Low", "close": "Close", "volume": "Volume",
    })
    for c in ["Open", "High", "Low", "Close", "Volume"]:
        if c not in out.columns:
            out[c] = 0.0 if c == "Volume" else np.nan
        out[c] = pd.to_numeric(out[c], errors="coerce")
    if "Close" not in out.columns and "AdjClose" in out.columns:
        out["Close"] = pd.to_numeric(out["AdjClose"], errors="coerce")
    if not isinstance(out.index, pd.DatetimeIndex):
        out.index = pd.to_datetime(out.index, errors="coerce")
    return out.dropna(subset=["Open", "High", "Low", "Close"]).sort_index()

def resample_data(df: pd.DataFrame, tf: str) -> pd.DataFrame:
    if df.empty or tf == "일봉":
        return df
    rule_map = {"주봉": "W-FRI", "월봉": "ME"}
    rule = rule_map.get(tf)
    if rule is None:
        return df
    try:
        return df.resample(rule).agg({"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna()
    except Exception:
        old = {"주봉": "W-FRI", "월봉": "M"}.get(tf, rule)
        return df.resample(old).agg({"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna()

def resolve_symbol_meta(query: str, market_type: str = "통합") -> Dict:
    query = str(query).strip()
    meta = {"query": query, "is_kr": False, "kr_code": "", "kr_market": "", "display_name": query, "download_symbol": query}
    query_upper = query.upper()
    
    # 1. 넥스트레이드(NXT)나 한국거래소(KRX) 강제가 아닌 경우에만 해외 매핑 선 검사
    if "KRX" not in market_type and "NXT" not in market_type:
        if query in GLOBAL_NAME_TO_TICKER:
            ticker = GLOBAL_NAME_TO_TICKER[query]
            meta.update({"is_kr": False, "display_name": f"{query} ({ticker})", "download_symbol": ticker})
            return meta
        elif query_upper in GLOBAL_NAME_TO_TICKER:
            ticker = GLOBAL_NAME_TO_TICKER[query_upper]
            meta.update({"is_kr": False, "display_name": f"{query} ({ticker})", "download_symbol": ticker})
            return meta

    if "US" in market_type:
        meta.update({"is_kr": False, "display_name": query_upper, "download_symbol": query_upper})
        return meta

    if query.isdigit() and len(query) == 6:
        meta.update({"is_kr": True, "kr_code": query.zfill(6), "kr_market": "KOSPI", "display_name": query.zfill(6)})
        return meta
    if query in KR_NAME_TO_CODE:
        meta.update({"is_kr": True, "kr_code": KR_NAME_TO_CODE[query], "kr_market": "KOSPI", "display_name": query})
        return meta
    krx = load_krx_stocks()
    if not krx.empty:
        try:
            if query.isdigit():
                m = krx[krx["Code"] == query.zfill(6)]
                if not m.empty:
                    r = m.iloc[0]
                    meta.update({"is_kr": True, "kr_code": str(r["Code"]), "kr_market": str(r.get("Market", "KOSPI")), "display_name": str(r.get("Name", query))})
                    return meta
            if is_korean_text(query):
                k2 = krx.copy()
                k2["NC"] = k2["Name"].astype(str).str.replace(" ", "", regex=False).str.upper()
                qn = query.replace(" ", "").upper()
                m = k2[k2["NC"] == qn]
                if m.empty:
                    m = k2[k2["Name"].astype(str).str.contains(query, case=False, na=False, regex=False)]
                if not m.empty:
                    r = m.iloc[0]
                    meta.update({"is_kr": True, "kr_code": str(r["Code"]), "kr_market": str(r.get("Market", "KOSPI")), "display_name": str(r.get("Name", query))})
                    return meta
        except Exception:
            pass

    if "KRX" in market_type or "NXT" in market_type:
        meta.update({"is_kr": True, "display_name": query})
        return meta

    if is_korean_text(query):
        meta.update({"is_kr": True, "display_name": query})
    else:
        meta.update({"is_kr": False, "display_name": query, "download_symbol": query})
    return meta

@st.cache_data(show_spinner=False, ttl=3600)
def fetch_usd_krw_rate() -> float:
    """실시간 USD/KRW 환율을 수집합니다."""
    try:
        import yfinance as yf
        ticker = yf.Ticker("USDKRW=X")
        df_rate = ticker.history(period="5d")
        if not df_rate.empty:
            return float(df_rate["Close"].iloc[-1])
    except Exception:
        pass
    return 1390.0 # 기본 fallback 환율 (2026 기준)

@st.cache_data(show_spinner=False, ttl=1800)
def yf_download_safe(symbol: str, start_dt, end_dt, interval: str = "1d") -> pd.DataFrame:
    for kwargs in [
        {"auto_adjust": True, "multi_level_index": False, "interval": interval},
        {"auto_adjust": True, "interval": interval},
        {"auto_adjust": False, "interval": interval},
    ]:
        try:
            raw = yf.download(symbol, start=start_dt, end=end_dt, progress=False, **kwargs)
            raw = normalize_price_cols(raw)
            if not raw.empty:
                return raw
        except Exception:
            continue
    return pd.DataFrame()

@st.cache_data(show_spinner=False, ttl=1800)
def download_price_data(query: str, start_dt, end_dt, market_type: str = "통합", timeframe: str = "일봉") -> Tuple[pd.DataFrame, Dict]:
    meta = resolve_symbol_meta(query, market_type=market_type)
    end_dl = pd.Timestamp(end_dt) + pd.Timedelta(days=1)
    
    # ── [고도화] 타임프레임별 다운로드 인터벌 계산 (yfinance 연동) ──
    interval = "1d"
    is_intraday = "분봉" in timeframe
    if is_intraday:
        if timeframe in ["1분봉", "3분봉"]:
            interval = "1m"
        else: # 5분봉, 10분봉
            interval = "5m"

    # 분봉(인트라데이) 분석일 경우, 데이터 품질을 위해 FDR을 우회하고 yfinance로 단일 통일합니다.
    if not is_intraday:
        if meta["is_kr"] and meta["kr_code"] and FDR_AVAILABLE:
            try:
                raw = fdr.DataReader(meta["kr_code"], start=start_dt, end=end_dt)
                raw = normalize_price_cols(raw)
                if not raw.empty:
                    return raw, meta
            except Exception:
                pass
    if meta["is_kr"] and meta["kr_code"]:
        for sym in resolve_kr_candidates(meta["kr_code"], meta["kr_market"]):
            raw = yf_download_safe(sym, start_dt, end_dl, interval=interval)
            if not raw.empty:
                meta["download_symbol"] = sym
                return raw, meta
    if not meta["is_kr"]:
        symbol = meta.get("download_symbol", query)
        raw = yf_download_safe(symbol, start_dt, end_dl, interval=interval)
        if not raw.empty:
            return raw, meta
    if FDR_AVAILABLE:
        try:
            raw = fdr.DataReader(query, start=start_dt, end=end_dt)
            raw = normalize_price_cols(raw)
            if not raw.empty:
                return raw, meta
        except Exception:
            pass
    return pd.DataFrame(), meta

@st.cache_data(show_spinner=False, ttl=300)
def download_intraday_data(symbol: str, interval: str = "15m", period: str = "5d") -> pd.DataFrame:
    try:
        import yfinance as yf
        df = yf.download(symbol, period=period, interval=interval)
        if df is not None and not df.empty:
            df = normalize_price_cols(df)
            return df
    except Exception as e:
        pass
    return pd.DataFrame()

@st.cache_data(show_spinner=False, ttl=1800)
def get_investor_data_naver(code: str, sd_str: str, ed_str: str) -> pd.DataFrame:
    try:
        import requests
    except Exception:
        requests = None
    all_rows: List[pd.DataFrame] = []
    sd_dt = pd.Timestamp(sd_str)
    ed_dt = pd.Timestamp(ed_str)
    for page in range(1, 35):
        url = f"https://finance.naver.com/item/frgn.naver?code={code}&page={page}"
        try:
            if requests is not None:
                r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8)
                html_text = r.text
            else:
                import urllib.request
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=8) as resp:
                    html_text = resp.read().decode("euc-kr", errors="ignore")
            tables = pd.read_html(StringIO(html_text))
        except Exception:
            break
        stop_early = False
        for t in tables:
            try:
                if isinstance(t.columns, pd.MultiIndex):
                    t.columns = [b if a == b else f"{a}_{b}" for a, b in t.columns]
                cols = [str(c) for c in t.columns]
                if not (any("날짜" in c for c in cols) and any("외국인" in c for c in cols)):
                    continue
                date_col = next(c for c in t.columns if "날짜" in str(c))
                t = t.dropna(how="all").dropna(subset=[date_col]).copy()
                t["_date"] = pd.to_datetime(t[date_col].astype(str).str.replace(".", "-", regex=False), errors="coerce")
                t = t.dropna(subset=["_date"])
                if t.empty:
                    continue
                all_rows.append(t)
                if pd.notna(t["_date"].min()) and t["_date"].min() < sd_dt:
                    stop_early = True
                break
            except Exception:
                continue
        if stop_early:
            break
    if not all_rows:
        return pd.DataFrame()
    df = pd.concat(all_rows, ignore_index=True).set_index("_date").sort_index()
    df = df.loc[sd_dt:ed_dt]
    if df.empty:
        return pd.DataFrame()
    result = pd.DataFrame(index=df.index)
    for col in df.columns:
        cs = str(col)
        if "기관" in cs and "순매매" in cs:
            result["institution_net"] = pd.to_numeric(df[col], errors="coerce").fillna(0)
        elif "외국인" in cs and "순매매" in cs:
            result["foreign_net"] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    if "foreign_net" not in result.columns:
        result["foreign_net"] = 0.0
    if "institution_net" not in result.columns:
        result["institution_net"] = 0.0
    result["individual_net"] = -(result["foreign_net"] + result["institution_net"])
    return result

# ══════════════════════════════════════════════════════════════════════
# INDICATORS / FACTORS / RISK
# ══════════════════════════════════════════════════════════════════════

def calc_atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    h, l, c = df["High"].astype(float), df["Low"].astype(float), df["Close"].astype(float)
    tr = pd.concat([(h - l).abs(), (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    return tr.rolling(period, min_periods=1).mean()

def calc_rsi(close: pd.Series, period: int = 14) -> pd.Series:
    diff = close.diff()
    gain = diff.clip(lower=0).rolling(period, min_periods=1).mean()
    loss = (-diff.clip(upper=0)).rolling(period, min_periods=1).mean()
    rs = gain / (loss + 1e-9)
    return 100 - (100 / (1 + rs))

def calc_macd(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    ef = close.ewm(span=fast, adjust=False, min_periods=1).mean()
    es = close.ewm(span=slow, adjust=False, min_periods=1).mean()
    macd = ef - es
    sig = macd.ewm(span=signal, adjust=False, min_periods=1).mean()
    hist = macd - sig
    return macd, sig, hist

def calc_bbands(close: pd.Series, period: int = 20, nstd: float = 2.0):
    mid = close.rolling(period, min_periods=1).mean()
    std = close.rolling(period, min_periods=1).std().fillna(0)
    upper = mid + nstd * std
    lower = mid - nstd * std
    width = (upper - lower) / (mid + 1e-9)
    pct_b = (close - lower) / (upper - lower + 1e-9)
    return mid, upper, lower, width, pct_b

def calc_vwap(df: pd.DataFrame) -> pd.Series:
    tp = (df["High"] + df["Low"] + df["Close"]) / 3
    vol = df["Volume"].astype(float).fillna(0)
    if float(vol.sum()) <= 0:
        return df["Close"].copy()
    return (tp * vol).cumsum() / (vol.cumsum() + 1e-9)

def calc_obv(df: pd.DataFrame) -> pd.Series:
    c = df["Close"].astype(float)
    v = df["Volume"].astype(float).fillna(0)
    return (np.sign(c.diff()).fillna(0) * v).cumsum()

def calc_adx(df: pd.DataFrame, period: int = 14):
    h = df["High"].astype(float)
    l = df["Low"].astype(float)
    c = df["Close"].astype(float)
    up = h.diff()
    dn = -l.diff()
    plus_dm = np.where((up > dn) & (up > 0), up, 0.0)
    minus_dm = np.where((dn > up) & (dn > 0), dn, 0.0)
    tr = pd.concat([(h - l).abs(), (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(period, min_periods=1).mean()
    pdi = 100 * pd.Series(plus_dm, index=df.index).rolling(period, min_periods=1).mean() / (atr + 1e-9)
    mdi = 100 * pd.Series(minus_dm, index=df.index).rolling(period, min_periods=1).mean() / (atr + 1e-9)
    dx = 100 * (pdi - mdi).abs() / (pdi + mdi + 1e-9)
    adx = dx.rolling(period, min_periods=1).mean()
    return adx, pdi, mdi

def compute_indicators(df: pd.DataFrame) -> Dict:
    close = df["Close"].astype(float)
    vol = df["Volume"].astype(float).fillna(0)
    ma20 = close.rolling(20, min_periods=1).mean()
    ma60 = close.rolling(60, min_periods=1).mean()
    ma120 = close.rolling(120, min_periods=1).mean()
    ema9 = close.ewm(span=9, adjust=False, min_periods=1).mean()
    atr = calc_atr_wilder(df, 14)
    rsi = calc_rsi_wilder(close, 14)
    macd, signal, hist = calc_macd(close)
    bb_mid, bb_upper, bb_lower, bb_width, pct_b = calc_bbands(close)
    vwap = calc_vwap(df)
    obv = calc_obv(df)
    adx, plus_di, minus_di = calc_adx_wilder(df, 14)
    vol20 = vol.rolling(20, min_periods=1).mean()
    zeros = pd.Series(0.0, index=df.index)
    return {
        "close": close, "vol": vol, "ma20": ma20, "ma60": ma60, "ma120": ma120, "ema9": ema9,
        "atr": atr, "rsi": rsi, "macd": macd, "signal": signal, "hist": hist,
        "bb_mid": bb_mid, "bb_upper": bb_upper, "bb_lower": bb_lower, "bb_width": bb_width, "pct_b": pct_b,
        "vwap": vwap, "obv": obv, "vol20": vol20, "vol_ratio": vol / (vol20 + 1e-9),
        "adx": adx, "plus_di": plus_di, "minus_di": minus_di,
        "foreign_net": zeros.copy(), "institution_net": zeros.copy(), "individual_net": zeros.copy(),
    }

def market_regime(ind: Dict) -> Dict:
    close = ind["close"]
    ema20 = close.ewm(span=20, adjust=False, min_periods=1).mean()
    ema60 = close.ewm(span=60, adjust=False, min_periods=1).mean()
    n = min(max(len(close) - 1, 2), 7)
    slope = (float(ema20.iloc[-1]) - float(ema20.iloc[-n])) / (abs(float(ema20.iloc[-n])) + 1e-9)
    trend_score = int(sum([
        float(ema20.iloc[-1]) > float(ema60.iloc[-1]),
        float(close.iloc[-1]) > float(ema20.iloc[-1]),
        float(ind["adx"].iloc[-1]) > 22,
        abs(slope) > 0.012,
        float(ind["vol_ratio"].iloc[-1]) > 1.0,
    ]))
    bbw_med = float(ind["bb_width"].rolling(60, min_periods=1).median().iloc[-1])
    atr_pct = float(ind["atr"].iloc[-1]) / (float(close.iloc[-1]) + 1e-9)
    vol_high = atr_pct > 0.028 or float(ind["bb_width"].iloc[-1]) > bbw_med * 1.25
    squeeze = float(ind["bb_width"].iloc[-1]) < bbw_med * 0.75 and float(ind["adx"].iloc[-1]) < 18
    if trend_score >= 4 and not vol_high:
        regime = "추세장"
    elif trend_score >= 3 and vol_high:
        regime = "고변동 추세"
    elif squeeze:
        regime = "박스권(스퀴즈)"
    elif float(ind["adx"].iloc[-1]) < 20:
        regime = "박스권"
    else:
        regime = "전환 국면"
    return {"regime": regime, "trend_score": trend_score, "adx": float(ind["adx"].iloc[-1]), "atr_pct": atr_pct * 100, "ema20": float(ema20.iloc[-1]), "ema60": float(ema60.iloc[-1]), "squeeze": squeeze}

@st.cache_data(show_spinner=False, ttl=3600)
def load_fundamentals(symbol: str) -> Dict:
    out = {"roe": np.nan, "pe": np.nan, "pb": np.nan, "ps": np.nan, "quality_score": 50.0, "value_score": 50.0}
    try:
        tkr = yf.Ticker(symbol)
        info = tkr.info or {}
        roe = info.get("returnOnEquity")
        pe = info.get("trailingPE")
        pb = info.get("priceToBook")
        ps = info.get("priceToSalesTrailing12Months")
        out["roe"] = float(roe) * 100 if roe is not None else np.nan
        out["pe"] = float(pe) if pe is not None else np.nan
        out["pb"] = float(pb) if pb is not None else np.nan
        out["ps"] = float(ps) if ps is not None else np.nan
        q = 50
        if np.isfinite(out["roe"]):
            q += 12 if out["roe"] >= 12 else (-10 if out["roe"] < 5 else 0)
        v = 50
        if np.isfinite(out["pe"]):
            v += 12 if out["pe"] < 15 else (-12 if out["pe"] > 40 else 0)
        if np.isfinite(out["pb"]):
            v += 10 if out["pb"] < 2 else (-10 if out["pb"] > 8 else 0)
        if np.isfinite(out["ps"]):
            v += 8 if out["ps"] < 3 else (-8 if out["ps"] > 10 else 0)
        out["quality_score"] = float(np.clip(q, 0, 100))
        out["value_score"] = float(np.clip(v, 0, 100))
    except Exception:
        pass
    return out

def factor_scores(ind: Dict, fund: Optional[Dict] = None) -> Dict:
    close = ind["close"]
    r5 = float(close.pct_change(5).fillna(0).iloc[-1])
    r20 = float(close.pct_change(20).fillna(0).iloc[-1])
    r60 = float(close.pct_change(60).fillna(0).iloc[-1])
    rsi = float(ind["rsi"].iloc[-1])
    momentum = 0.0
    momentum += 20 if r20 > 0 else 0
    momentum += 15 if r60 > 0 else 0
    momentum += 15 if float(ind["macd"].iloc[-1]) > float(ind["signal"].iloc[-1]) else 0
    momentum += 15 if rsi > 50 else 0
    momentum += 10 if r5 > 0 else 0
    momentum += 10 if float(close.iloc[-1]) > float(ind["ma20"].iloc[-1]) else 0
    momentum += 15 if float(ind["adx"].iloc[-1]) > 20 else 0
    volume = 0.0
    volume += 35 if float(ind["vol_ratio"].iloc[-1]) > 1.2 else (20 if float(ind["vol_ratio"].iloc[-1]) > 1.0 else 0)
    volume += 30 if float(close.iloc[-1]) > float(ind["vwap"].iloc[-1]) else 0
    obv_ma = float(ind["obv"].rolling(20, min_periods=1).mean().iloc[-1])
    volume += 35 if float(ind["obv"].iloc[-1]) > obv_ma else 0
    timing = 0.0
    timing += 20 if float(close.iloc[-1]) > float(ind["ma20"].iloc[-1]) else 0
    timing += 15 if float(ind["ma20"].iloc[-1]) > float(ind["ma60"].iloc[-1]) else 0
    timing += 15 if float(ind["pct_b"].iloc[-1]) > 0.5 else 0
    timing += 10 if 40 <= rsi <= 70 else 0
    timing += 15 if float(ind["adx"].iloc[-1]) > 20 else 0
    timing += 10 if float(close.iloc[-1]) > float(ind["ma120"].iloc[-1]) else 0
    quality = 55.0 if fund is None else float(fund.get("quality_score", 55.0))
    value = 50.0 if fund is None else float(fund.get("value_score", 50.0))
    total = round(momentum * 0.30 + volume * 0.18 + timing * 0.22 + quality * 0.17 + value * 0.13, 1)
    return {
        "momentum": round(momentum, 1), "volume": round(volume, 1), "timing": round(min(timing, 100), 1),
        "quality": round(min(quality, 100), 1), "value": round(min(value, 100), 1), "total": total,
        "rsi": rsi, "macd": float(ind["macd"].iloc[-1]), "signal": float(ind["signal"].iloc[-1]),
        "vol_spike": float(ind["vol_ratio"].iloc[-1]), "pct_b": float(ind["pct_b"].iloc[-1]),
    }


def compute_fundamental_risk_adjustment(fund: Optional[Dict]) -> Dict:
    """펀더멘털 과열/취약 리스크를 최종 투자점수에 반영합니다.

    기존 최종 등급은 기술적 구조 비중이 높아, 고PER·저ROE·고PBR 종목도
    차트가 좋으면 과도하게 긍정적으로 나올 수 있었습니다. 이 보정값은
    투자등급 산출 시 밸류에이션/수익성 리스크를 안전장치로 반영합니다.
    """
    if not isinstance(fund, dict):
        return {"adj": 0.0, "reasons": []}
    adj = 0.0
    reasons: List[str] = []
    pe = safe_float(fund.get("pe"), np.nan)
    pb = safe_float(fund.get("pb"), np.nan)
    ps = safe_float(fund.get("ps"), np.nan)
    roe = safe_float(fund.get("roe"), np.nan)
    value_score = safe_float(fund.get("value_score"), np.nan)
    quality_score = safe_float(fund.get("quality_score"), np.nan)

    if np.isfinite(pe):
        if pe <= 0:
            adj -= 5; reasons.append("PER 음수/적자 가능성")
        elif pe >= 70:
            adj -= 8; reasons.append(f"PER {pe:.1f}배 고평가 부담")
        elif pe >= 45:
            adj -= 5; reasons.append(f"PER {pe:.1f}배 과열권")
        elif 0 < pe <= 12:
            adj += 4; reasons.append(f"PER {pe:.1f}배 저평가 매력")
    if np.isfinite(pb):
        if pb >= 12:
            adj -= 6; reasons.append(f"PBR {pb:.1f}배 자산가치 부담")
        elif pb >= 7:
            adj -= 3; reasons.append(f"PBR {pb:.1f}배 다소 높음")
        elif 0 < pb <= 1.2:
            adj += 3; reasons.append(f"PBR {pb:.1f}배 자산가치 매력")
    if np.isfinite(ps):
        if ps >= 15:
            adj -= 4; reasons.append(f"PSR {ps:.1f}배 매출 대비 고평가")
        elif 0 < ps <= 1.5:
            adj += 2; reasons.append(f"PSR {ps:.1f}배 매출 대비 저평가")
    if np.isfinite(roe):
        if roe < 0:
            adj -= 7; reasons.append(f"ROE {roe:.1f}% 적자/자본효율 취약")
        elif roe < 5:
            adj -= 3; reasons.append(f"ROE {roe:.1f}% 낮은 수익성")
        elif roe >= 18:
            adj += 5; reasons.append(f"ROE {roe:.1f}% 우수한 자본효율")
    if np.isfinite(value_score) and value_score < 35:
        adj -= 3; reasons.append("밸류에이션 점수 낮음")
    if np.isfinite(quality_score) and quality_score >= 70:
        adj += 2; reasons.append("재무 품질 점수 양호")
    return {"adj": float(np.clip(adj, -15, 10)), "reasons": reasons[:5]}


def assess_analysis_reliability(raw_data: pd.DataFrame, df: pd.DataFrame, ind: Dict, meta: Dict, fundamentals: Optional[Dict], flow_has_data: bool) -> Dict:
    """데이터/분석 신뢰도를 점수화합니다.

    데이터 부족·최신성 부족·거래량 0·수급/재무 누락 등은 투자 판단의 신뢰도를 떨어뜨리므로
    별도 신뢰도 카드와 리포트에 반영합니다.
    """
    score = 100.0
    warnings_out: List[str] = []
    rows = len(df) if isinstance(df, pd.DataFrame) else 0
    if rows < 80:
        score -= 18; warnings_out.append(f"봉 수 부족({rows}개): 장기 추세 신뢰도 낮음")
    elif rows < 140:
        score -= 8; warnings_out.append(f"봉 수가 다소 적음({rows}개)")
    try:
        last_dt = pd.Timestamp(df.index[-1]).tz_localize(None)
        today = pd.Timestamp(datetime.today().date())
        stale_days = max((today - last_dt.normalize()).days, 0)
        if stale_days >= 14:
            score -= 20; warnings_out.append(f"데이터 기준일이 {stale_days}일 전")
        elif stale_days >= 5:
            score -= 8; warnings_out.append(f"최근 거래 데이터 지연 가능성({stale_days}일)")
    except Exception:
        score -= 8; warnings_out.append("데이터 기준일 확인 불가")
    try:
        vol_mean = float(df["Volume"].tail(20).fillna(0).mean())
        if vol_mean <= 0:
            score -= 15; warnings_out.append("최근 거래량 데이터가 0 또는 누락")
    except Exception:
        score -= 5; warnings_out.append("거래량 품질 확인 불가")
    try:
        core_nan = 0
        for k in ["rsi", "atr", "macd", "signal", "ma20", "ma60"]:
            v = ind.get(k)
            if v is None or not np.isfinite(float(v.iloc[-1])):
                core_nan += 1
        if core_nan:
            score -= core_nan * 6; warnings_out.append(f"핵심 기술지표 {core_nan}개 누락/NaN")
    except Exception:
        score -= 10; warnings_out.append("기술지표 품질 확인 실패")
    if meta.get("is_kr") and not flow_has_data:
        score -= 8; warnings_out.append("국내 수급 데이터 미확인")
    if not isinstance(fundamentals, dict) or not any(np.isfinite(safe_float(fundamentals.get(k), np.nan)) for k in ["pe", "pb", "roe"]):
        score -= 10; warnings_out.append("재무/밸류에이션 데이터 부족")
    score = float(np.clip(score, 0, 100))
    if score >= 85:
        grade, status = "높음", "good"
    elif score >= 70:
        grade, status = "보통 이상", "info"
    elif score >= 55:
        grade, status = "주의", "warn"
    else:
        grade, status = "낮음", "bad"
    return {"score": score, "grade": grade, "status": status, "warnings": warnings_out[:6]}

# ══════════════════════════════════════════════════════════════════════
# ADVANCED WAVE DETECTION FOR KRX
# ══════════════════════════════════════════════════════════════════════

def detect_local_extrema(values: np.ndarray, order: int = 5, mode: str = "max") -> List[int]:
    out: List[int] = []
    if len(values) < order * 2 + 1:
        return out
    for i in range(order, len(values) - order):
        window = values[i - order:i + order + 1]
        center = values[i]
        if mode == "max":
            if center == np.max(window) and int(np.argmax(window)) == order:
                out.append(i)
        else:
            if center == np.min(window) and int(np.argmin(window)) == order:
                out.append(i)
    return out

def build_pivot_candidates(df: pd.DataFrame, orders: Tuple[int, ...] = (3, 5, 8, 13)) -> List[Dict]:
    sub = df.copy()
    highs = sub["High"].values.astype(float)
    lows = sub["Low"].values.astype(float)
    vol = sub["Volume"].astype(float).fillna(0)
    vol_ratio = vol / (vol.rolling(20, min_periods=1).mean() + 1e-9)
    pool: Dict[Tuple[int, str], Dict] = {}
    n = len(sub)
    for order in orders:
        hi_idx = detect_local_extrema(highs, order=order, mode="max")
        lo_idx = detect_local_extrema(lows, order=order, mode="min")
        for i in hi_idx:
            left = max(0, i - order * 2)
            right = min(n - 1, i + order * 2)
            prom = (highs[i] - np.min(lows[left:right + 1])) / (highs[i] + 1e-9)
            score = order * 1.2 + prom * 100 + safe_float(vol_ratio.iloc[i], 1.0) * 3
            key = (i, "H")
            if key not in pool or score > pool[key]["score"]:
                pool[key] = {"idx": i, "type": "H", "price": float(highs[i]), "score": float(score)}
        for i in lo_idx:
            left = max(0, i - order * 2)
            right = min(n - 1, i + order * 2)
            prom = (np.max(highs[left:right + 1]) - lows[i]) / (lows[i] + 1e-9)
            score = order * 1.2 + prom * 100 + safe_float(vol_ratio.iloc[i], 1.0) * 3
            key = (i, "L")
            if key not in pool or score > pool[key]["score"]:
                pool[key] = {"idx": i, "type": "L", "price": float(lows[i]), "score": float(score)}
    return sorted(pool.values(), key=lambda x: x["idx"])

def filter_pivots_for_krx(df: pd.DataFrame, candidates: List[Dict], is_kr: bool = False) -> List[Dict]:
    if not candidates:
        return []
    close = df["Close"].astype(float)
    atr = calc_atr_wilder(df, 14)
    atr_pct_med = float((atr / (close + 1e-9)).tail(min(60, len(df))).median())
    min_move = max(0.035 if is_kr else 0.045, atr_pct_med * (2.4 if is_kr else 2.0))
    min_bars = 4 if is_kr else 5
    filtered: List[Dict] = [candidates[0]]
    for cand in candidates[1:]:
        prev = filtered[-1]
        if cand["type"] == prev["type"]:
            better = cand["price"] > prev["price"] if cand["type"] == "H" else cand["price"] < prev["price"]
            if better or cand["score"] > prev["score"]:
                filtered[-1] = cand
            continue
        move = abs(cand["price"] / (prev["price"] + 1e-9) - 1)
        gap = cand["idx"] - prev["idx"]
        if move >= min_move and gap >= min_bars:
            filtered.append(cand)
        else:
            if cand["score"] > prev["score"] and move >= min_move * 0.7:
                filtered[-1] = cand
    return filtered

def choose_swing_from_pivots(df: pd.DataFrame, pivots: List[Dict], mode: str = "dominant") -> Optional[Dict]:
    if len(pivots) < 2:
        return None
    last_idx = len(df) - 1
    best = None
    best_score = -1e18
    for i in range(len(pivots) - 1):
        a, b = pivots[i], pivots[i + 1]
        if a["type"] == b["type"]:
            continue
        low_price = min(a["price"], b["price"])
        high_price = max(a["price"], b["price"])
        move_pct = high_price / (low_price + 1e-9) - 1
        bars = max(1, b["idx"] - a["idx"])
        recency = 1.0 / (1.0 + max(0, last_idx - b["idx"]) / 40)
        score = move_pct * 180 + min(bars, 80) * 0.18 + a["score"] * 0.12 + b["score"] * 0.12
        if mode == "recent":
            score += recency * 35 + b["score"] * 0.12
        else:
            score += recency * 12 + move_pct * 55
        if score > best_score:
            direction = "up" if a["type"] == "L" and b["type"] == "H" else "down"
            best_score = score
            best = {
                "name": mode, "direction": direction,
                "start_date": df.index[a["idx"]], "end_date": df.index[b["idx"]],
                "low_date": df.index[a["idx"]] if a["type"] == "L" else df.index[b["idx"]],
                "high_date": df.index[a["idx"]] if a["type"] == "H" else df.index[b["idx"]],
                "low_price": float(low_price), "high_price": float(high_price),
                "range": float(high_price - low_price),
                "a_idx": int(a["idx"]), "b_idx": int(b["idx"]), "score": float(score),
            }
    return best

def find_krx_swing(df: pd.DataFrame, lookback: int = 260, mode: str = "dominant", is_kr: bool = False) -> Optional[Dict]:
    sub = df.tail(min(len(df), lookback)).copy()
    if len(sub) < 25:
        return None
    pivots = build_pivot_candidates(sub, orders=(3, 5, 8, 13))
    pivots = filter_pivots_for_krx(sub, pivots, is_kr=is_kr)
    chosen = choose_swing_from_pivots(sub, pivots, mode=mode)
    if chosen is not None and chosen["range"] > 0:
        chosen["pivots"] = pivots
        return chosen
    hi_date, lo_date = sub["High"].idxmax(), sub["Low"].idxmin()
    direction = "down" if hi_date < lo_date else "up"
    return {
        "name": mode, "direction": direction,
        "start_date": hi_date if direction == "down" else lo_date,
        "end_date": lo_date if direction == "down" else hi_date,
        "low_date": lo_date, "high_date": hi_date,
        "low_price": float(sub.loc[lo_date, "Low"]), "high_price": float(sub.loc[hi_date, "High"]),
        "range": float(sub.loc[hi_date, "High"] - sub.loc[lo_date, "Low"]),
        "pivots": pivots, "score": 0.0,
    }

def build_fib_package(swing: Optional[Dict]) -> Optional[Dict]:
    if swing is None:
        return None
    low = float(swing["low_price"])
    high = float(swing["high_price"])
    span = float(high - low)
    if not np.isfinite(span) or span <= 0:
        return None
    ratios = [0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0]
    levels = {r: low + span * r for r in ratios}
    ext_up = {1.272: high + span * 0.272, 1.618: high + span * 0.618, 2.0: high + span}
    ext_dn = {1.272: low - span * 0.272, 1.618: low - span * 0.618, 2.0: low - span}
    return {"swing": swing, "low": low, "high": high, "range": span, "levels": levels, "ext_up": ext_up, "ext_dn": ext_dn}

def cluster_count(mask: pd.Series, min_gap: int = 4) -> int:
    idx = np.flatnonzero(mask.values)
    if len(idx) == 0:
        return 0
    c = 1
    last = idx[0]
    for cur in idx[1:]:
        if cur - last > min_gap:
            c += 1
        last = cur
    return c

def compress_touch_indices(indices: np.ndarray, min_gap: int = 5) -> List[int]:
    if len(indices) == 0:
        return []
    keep = [int(indices[0])]
    last = int(indices[0])
    for i in indices[1:]:
        ii = int(i)
        if ii - last > min_gap:
            keep.append(ii)
            last = ii
    return keep

def detect_level_touches(df: pd.DataFrame, level: float, tol: float, min_gap: int = 5) -> List[int]:
    mask = ((df["Low"] <= level + tol) & (df["High"] >= level - tol)) | (abs(df["Close"] - level) <= tol)
    idx = np.flatnonzero(mask.values)
    return compress_touch_indices(idx, min_gap=min_gap)

def locate_price_zone(levels: Dict[float, float], price: float) -> Dict:
    items = sorted(levels.items(), key=lambda x: x[1])
    if price <= items[0][1]:
        return {"state": "below_range", "lower": items[0], "upper": items[1]}
    if price >= items[-1][1]:
        return {"state": "above_range", "lower": items[-2], "upper": items[-1]}
    for i in range(1, len(items)):
        a, b = items[i - 1], items[i]
        if a[1] <= price <= b[1]:
            return {"state": "inside", "lower": a, "upper": b}
    return {"state": "inside", "lower": items[0], "upper": items[-1]}

def merge_confluence_rows(rows: List[Dict], tol: float) -> List[Dict]:
    if not rows:
        return []
    rows = sorted(rows, key=lambda x: x["price"])
    merged = [rows[0].copy()]
    for row in rows[1:]:
        prev = merged[-1]
        if abs(row["price"] - prev["price"]) <= tol:
            prev["price"] = (prev["price"] + row["price"]) / 2
            prev["labels"] = prev["labels"] + [t for t in row["labels"] if t not in prev["labels"]]
        else:
            merged.append(row.copy())
    return merged

def build_level_table(df: pd.DataFrame, ind: Dict, main_fib: Dict, recent_fib: Optional[Dict], current_price: float) -> Tuple[pd.DataFrame, List[Dict], Dict[float, List[int]]]:
    levels = main_fib["levels"]
    later_anchor = max(main_fib["swing"]["low_date"], main_fib["swing"]["high_date"])
    react_df = df.loc[df.index >= later_anchor].copy()
    if react_df.empty:
        react_df = df.copy()
    atr = float(ind["atr"].iloc[-1])
    tol = max(atr * 0.40, current_price * 0.005)
    ma20 = float(ind["ma20"].iloc[-1])
    ma60 = float(ind["ma60"].iloc[-1])
    ma120 = float(ind["ma120"].iloc[-1])
    vwap = float(ind["vwap"].iloc[-1])
    recent_levels = recent_fib["levels"] if recent_fib else {}
    rows: List[Dict] = []
    raw_confluence: List[Dict] = []
    touch_map: Dict[float, List[int]] = {}
    for ratio, level in levels.items():
        touch_idx = detect_level_touches(react_df, level, tol, min_gap=4)
        touch_map[ratio] = [react_df.index[i] for i in touch_idx]
        touches = len(touch_idx)
        gap_pct = (current_price / level - 1) * 100
        role = "지지 후보" if level <= current_price else "저항 후보"
        dist_pct = abs(current_price - level) / (current_price + 1e-9) * 100
        confluence_tags = []
        if abs(level - ma20) / current_price <= 0.012:
            confluence_tags.append("MA20")
        if abs(level - ma60) / current_price <= 0.015:
            confluence_tags.append("MA60")
        if abs(level - ma120) / current_price <= 0.020:
            confluence_tags.append("MA120")
        if abs(level - vwap) / current_price <= 0.012:
            confluence_tags.append("VWAP")
        if recent_levels:
            near_recent = [f"최근 {r:.3f}" for r, lv in recent_levels.items() if abs(level - lv) / current_price <= 0.008]
            confluence_tags.extend(near_recent)
        if confluence_tags:
            raw_confluence.append({"price": float(level), "labels": [f"메인 {ratio:.3f}"] + confluence_tags})
        importance = "핵심" if ratio in [0.382, 0.5, 0.618] else ("중요" if ratio in [0.236, 0.786] else "기준")
        if touches >= 4:
            comment = "반복 지지/저항이 매우 자주 발생한 핵심 반응대"
        elif dist_pct <= 1.5:
            comment = "현재가와 매우 가까워 실전 분기선 역할"
        elif confluence_tags:
            comment = "복수 지표가 겹친 컨플루언스 구간"
        else:
            comment = "구조 기준선으로 참고할 가격대"
        strength = round(touches * 22 + len(confluence_tags) * 18 + max(0, 12 - dist_pct * 3), 1)
        rows.append({"비율": f"{ratio:.3f}", "가격": float(level), "현재가 괴리(%)": round(gap_pct, 2), "역할": role, "반응 횟수": int(touches), "컨플루언스": ", ".join(confluence_tags) if confluence_tags else "-", "중요도": importance, "강도 점수": strength, "해석": comment})
    confluence = merge_confluence_rows(raw_confluence, tol=max(tol, current_price * 0.004))
    table = pd.DataFrame(rows).sort_values("가격", ascending=False).reset_index(drop=True)
    return table, confluence, touch_map

def analyze_trend_context(ind: Dict, current_price: float) -> Dict:
    ma20, ma60, ma120 = [float(ind[k].iloc[-1]) for k in ["ma20", "ma60", "ma120"]]
    rsi = float(ind["rsi"].iloc[-1])
    macd = float(ind["macd"].iloc[-1])
    signal = float(ind["signal"].iloc[-1])
    vol_ratio = float(ind["vol_ratio"].iloc[-1])
    bb_upper = float(ind["bb_upper"].iloc[-1])
    bb_lower = float(ind["bb_lower"].iloc[-1])
    if current_price > ma20 > ma60 > ma120:
        structure = "상승 정배열"
    elif current_price < ma20 < ma60 < ma120:
        structure = "하락 역배열"
    else:
        structure = "혼조 / 전환 구간"
    if rsi >= 70:
        rsi_state = "과열권"
    elif rsi <= 30:
        rsi_state = "과매도권"
    else:
        rsi_state = "중립권"
    if macd > signal:
        macd_state = "MACD 상방 우위"
    else:
        macd_state = "MACD 하방 우위"
    if current_price >= bb_upper:
        bb_state = "볼린저 상단 근접 / 과열 경계"
    elif current_price <= bb_lower:
        bb_state = "볼린저 하단 근접 / 반등 경계"
    else:
        bb_state = "볼린저 중립 범위"
    return {"structure": structure, "rsi": rsi, "rsi_state": rsi_state, "macd_state": macd_state, "vol_ratio": vol_ratio, "bb_state": bb_state, "ma20": ma20, "ma60": ma60, "ma120": ma120}

def fib_position_score(current_ratio: float) -> float:
    if current_ratio >= 1.0: return 85
    if current_ratio >= 0.786: return 78
    if current_ratio >= 0.618: return 70
    if current_ratio >= 0.5: return 60
    if current_ratio >= 0.382: return 52
    if current_ratio >= 0.236: return 45
    return 35

def build_trade_plan(ind: Dict, main_fib: Dict, level_table: pd.DataFrame, hold_qty: int = 0, avg_price: float = 0.0) -> Dict:
    price = float(ind["close"].iloc[-1])
    atr = float(ind["atr"].iloc[-1])
    zone = locate_price_zone(main_fib["levels"], price)
    supports = level_table[level_table["가격"] <= price].sort_values("가격", ascending=False)
    resists = level_table[level_table["가격"] > price].sort_values("가격", ascending=True)
    s1 = float(supports.iloc[0]["가격"]) if not supports.empty else main_fib["low"]
    s2 = float(supports.iloc[1]["가격"]) if len(supports) >= 2 else main_fib["low"]
    r1 = float(resists.iloc[0]["가격"]) if not resists.empty else main_fib["high"]
    r2 = float(resists.iloc[1]["가격"]) if len(resists) >= 2 else main_fib["ext_up"][1.272]
    dip_entry = s1 * 1.002
    breakout_entry = r1 * 1.003
    stop = min(s1 - atr * 0.55, price - atr * 1.2)
    if stop >= price:
        stop = price - atr * 1.2
    target1 = r1
    target2 = r2
    target3 = float(main_fib["ext_up"][1.272]) if price <= main_fib["high"] else float(main_fib["ext_up"][1.618])
    if target1 <= price:
        target1 = max(price + atr * 1.5, r1)
    if target2 <= target1:
        target2 = max(target1 + atr * 1.5, r2)
    if target3 <= target2:
        target3 = max(target2 + atr * 1.8, float(main_fib["ext_up"][1.272]))
    per_share_risk = max(price - stop, 1e-9)
    rr1 = (target1 - price) / per_share_risk
    rr2 = (target2 - price) / per_share_risk
    rr3 = (target3 - price) / per_share_risk
    current_ratio = (price - main_fib["low"]) / (main_fib["range"] + 1e-9)
    macd_up = float(ind["macd"].iloc[-1]) > float(ind["signal"].iloc[-1])
    vol_good = float(ind["vol_ratio"].iloc[-1]) > 1.1
    rsi = float(ind["rsi"].iloc[-1])
    if zone["state"] == "inside" and zone["lower"][0] >= 0.618 and macd_up:
        signal_grade = "A"
        action = "강한 추세 보유 / 눌림 매수 우세"
        tactical = "0.618 이상에서 버티고 있어 추세 재개형 구조. 추격보다 0.618~0.786 되돌림 확인 후 분할 접근이 유리합니다."
    elif price > r1 and macd_up and vol_good:
        signal_grade = "A"
        action = "실전 돌파 매수 구간"
        tactical = "핵심 저항 상단 종가 안착 + 거래량 동반 시 추세 추종형 진입이 유효합니다."
    elif zone["state"] == "inside" and 0.382 <= current_ratio < 0.618:
        signal_grade = "B"
        action = "중립 박스 / 확인 후 진입"
        tactical = "중간 비율대라 방향 확정 전까지는 추격 금지. 0.618 돌파 확인 또는 0.382 재지지 확인이 먼저입니다."
    elif price <= s1 * 1.01 and rsi <= 38:
        signal_grade = "B"
        action = "기술적 반등 감시 구간"
        tactical = "핵심 지지권 근처입니다. 양봉 전환·거래량 회복이 붙을 때만 단기 반등형 접근이 가능합니다."
    elif price < s1 and float(ind["macd"].iloc[-1]) < float(ind["signal"].iloc[-1]):
        signal_grade = "D"
        action = "지지 이탈 / 방어 우선"
        tactical = "지지선 이탈 후 모멘텀까지 약합니다. 신규 매수보다 현금 비중과 손절 라인 관리가 우선입니다."
    else:
        signal_grade = "C"
        action = "관망 또는 소액 탐색"
        tactical = "구조가 애매하므로 리스크를 작게 유지하고 확인 신호를 기다리는 것이 유리합니다."
    holder_comment = ""
    if hold_qty > 0 and avg_price > 0:
        pnl_pct = (price / avg_price - 1) * 100
        if pnl_pct >= 12 and price >= r1 * 0.99:
            holder_comment = "보유자는 핵심 저항권 접근 시 20~30% 분할 익절 후 나머지 물량은 추세 보유 전략이 효율적입니다."
        elif pnl_pct < 0 and price <= s1 * 1.01:
            holder_comment = "손실 보유자는 무작정 물타기보다 지지 확인 후 대응이 바람직합니다. 지지 재이탈 시 손절 우선입니다."
        else:
            holder_comment = "보유자는 손절 기준을 0.382 또는 직전 스윙 저점 하단으로 명확히 두고 관리하는 것이 좋습니다."
    return {"signal_grade": signal_grade, "action": action, "tactical": tactical, "holder_comment": holder_comment,
            "dip_entry": float(dip_entry), "breakout_entry": float(breakout_entry), "stop": float(stop),
            "target1": float(target1), "target2": float(target2), "target3": float(target3),
            "rr1": float(rr1), "rr2": float(rr2), "rr3": float(rr3),
            "support1": float(s1), "support2": float(s2), "resist1": float(r1), "resist2": float(r2)}

def build_scenarios(ind: Dict, main_fib: Dict, trade_plan: Dict, factors: Dict, regime: Dict) -> Dict:
    price = float(ind["close"].iloc[-1])
    atr = float(ind["atr"].iloc[-1])
    bull = 36; base = 34; bear = 30
    if price > float(ind["ma20"].iloc[-1]): bull += 8
    else: bear += 8
    if float(ind["macd"].iloc[-1]) > float(ind["signal"].iloc[-1]): bull += 7
    else: bear += 7
    if regime["trend_score"] >= 4: bull += 10
    if factors["rsi"] >= 70: bear += 4
    elif factors["rsi"] <= 35: bull += 4
    if factors["vol_spike"] > 1.3: bull += 5
    if price < trade_plan["support1"]: bear += 10; bull -= 5
    total = max(bull + base + bear, 1)
    return {"bull_prob": bull / total * 100, "base_prob": base / total * 100, "bear_prob": bear / total * 100,
            "bull_low": price, "bull_high": max(trade_plan["target2"], price + atr * 2.2),
            "base_low": trade_plan["support1"], "base_high": trade_plan["resist1"],
            "bear_low": min(main_fib["ext_dn"][1.272], price - atr * 2.2), "bear_high": price}

def build_alerts(ind: Dict, regime: Dict, trade_plan: Dict, main_fib: Dict, level_table: pd.DataFrame) -> List[Tuple[str, str, str]]:
    alerts: List[Tuple[str, str, str]] = []
    price = float(ind["close"].iloc[-1])
    rsi = float(ind["rsi"].iloc[-1])
    vol_spike = float(ind["vol_ratio"].iloc[-1])
    macd_up = float(ind["macd"].iloc[-1]) > float(ind["signal"].iloc[-1])
    current_ratio = (price - main_fib["low"]) / (main_fib["range"] + 1e-9)
    recent_vol = float(ind["vol"].tail(20).mean()) if "vol" in ind else 0.0
    if recent_vol <= 0:
        alerts.append(("warn", "🪫", "최근 거래량이 0에 가깝습니다. VWAP·거래량 기반 신호와 등급의 신뢰도가 낮으니 가격 구조 위주로 판단하세요."))
    if vol_spike >= 2.0:
        alerts.append(("hot", "🔴", "거래량 폭발: 최근 20봉 평균 대비 2배 이상 증가. 추세 가속 혹은 분배 가능성 동시 경계."))
    elif vol_spike >= 1.4:
        alerts.append(("warn", "🟡", "거래량 증가: 가격대 돌파·이탈 신호의 신뢰도가 높아질 수 있는 구간."))
    if rsi >= 74:
        alerts.append(("warn", "⚠️", f"RSI 과열 구간({rsi:.1f}). 상단 비율권에서는 추격매수보다 분할익절·눌림대기 우선."))
    elif rsi <= 30:
        alerts.append(("ok", "💎", f"RSI 과매도({rsi:.1f}). 핵심 피보나치 지지권과 겹치면 기술적 반등 후보."))
    if abs(price - trade_plan["support1"]) / price <= 0.01:
        alerts.append(("info", "📌", f"현재가가 핵심 지지 {fmt_price(trade_plan['support1'])} 근처. 종가 지지 여부가 중요합니다."))
    if abs(price - trade_plan["resist1"]) / price <= 0.01:
        alerts.append(("warn", "🚧", f"현재가가 핵심 저항 {fmt_price(trade_plan['resist1'])} 근처. 거래량 동반 돌파 여부 확인 필요."))
    if current_ratio >= 0.618 and macd_up:
        alerts.append(("ok", "✅", "0.618 이상 + MACD 상방: 추세 재개형 피보나치 구조가 유지되고 있습니다."))
    if current_ratio < 0.382 and not macd_up:
        alerts.append(("hot", "🔻", "0.382 하회 + MACD 약세: 되돌림보다 구조적 재하락 가능성에 유의해야 합니다."))
    if regime["regime"] == "박스권(스퀴즈)":
        alerts.append(("info", "🌪", "변동성 스퀴즈: 방향성 한 번 정해지면 빠른 추세 전개 가능성이 있습니다."))
    if not alerts:
        alerts.append(("ok", "✅", "현재 특별한 위험 경보는 약한 편입니다."))
    return alerts

def build_fib_commentary(df: pd.DataFrame, ind: Dict, main_fib: Dict, recent_fib: Optional[Dict], level_table: pd.DataFrame, confluence: List[Dict], trade_plan: Dict, unit: str) -> List[Dict]:
    price = float(ind["close"].iloc[-1])
    current_ratio = (price - main_fib["low"]) / (main_fib["range"] + 1e-9)
    current_ratio = float(np.clip(current_ratio, -2, 3))
    zone = locate_price_zone(main_fib["levels"], price)
    trend_ctx = analyze_trend_context(ind, price)
    low_date = pd.Timestamp(main_fib["swing"]["low_date"]).strftime("%Y-%m-%d")
    high_date = pd.Timestamp(main_fib["swing"]["high_date"]).strftime("%Y-%m-%d")
    swing_dir = main_fib["swing"]["direction"]
    swing_range_pct = (main_fib["high"] / (main_fib["low"] + 1e-9) - 1) * 100
    if current_ratio >= 0.786: ratio_zone_txt = "상단 고비율 회복 구간(0.786 이상)"
    elif current_ratio >= 0.618: ratio_zone_txt = "강한 회복 / 추세 재개 분기 구간(0.618~0.786)"
    elif current_ratio >= 0.382: ratio_zone_txt = "중립 균형 구간(0.382~0.618)"
    elif current_ratio >= 0.236: ratio_zone_txt = "초기 반등 / 약한 회복 구간(0.236~0.382)"
    else: ratio_zone_txt = "저점 재시험 경계 구간(0.236 미만)"
    conf_text = ""
    if confluence:
        near = sorted(confluence, key=lambda x: abs(x["price"] - price))[:3]
        conf_text = " / ".join([f"{fmt_price(c['price'])}{unit} ({', '.join(c['labels'])})" for c in near])
    else:
        conf_text = "뚜렷한 다중 컨플루언스는 약한 편입니다."
    if zone["state"] == "inside":
        zone_text = f"현재가는 메인 피보나치 <strong>{zone['lower'][0]:.3f}</strong> ({fmt_price(zone['lower'][1])}{unit})와 <strong>{zone['upper'][0]:.3f}</strong> ({fmt_price(zone['upper'][1])}{unit}) 사이에서 힘겨루기 중입니다."
    elif zone["state"] == "above_range":
        zone_text = "현재가는 메인 스윙 1.000 상단을 넘어선 상태입니다. 이후 목표가는 피보나치 확장 1.272·1.618 체계로 보는 것이 더 적합합니다."
    else:
        zone_text = "현재가는 메인 스윙 0.000 하단부에 근접해 있습니다. 여기서 지지 실패가 나오면 구조적 재하락으로 해석해야 합니다."
    return [
        {"title": "1) 메인 스윙 구조 해석", "body": f"이번 피보나치의 메인 기준 파동은 <strong>{low_date}</strong> 저점 <strong>{fmt_price(main_fib['low'])}{unit}</strong> ~ <strong>{high_date}</strong> 고점 <strong>{fmt_price(main_fib['high'])}{unit}</strong> 범위입니다. 전체 파동폭은 <strong>{fmt_price(main_fib['range'])}{unit}</strong>, 변동률은 약 <strong>{swing_range_pct:.2f}%</strong>입니다. 현재 위치는 <strong>{ratio_zone_txt}</strong>으로 읽는 것이 타당합니다."},
        {"title": "2) 현재 가격 구간의 의미", "body": zone_text},
        {"title": "3) 핵심 지지·저항 사다리", "body": f"현재 실전 기준에서 가장 중요한 상단 저항은 <strong>{fmt_price(trade_plan['resist1'])}{unit}</strong>, 하단 1차 지지 후보는 <strong>{fmt_price(trade_plan['support1'])}{unit}</strong>입니다."},
        {"title": "4) 컨플루언스(중첩 신호) 분석", "body": f"가장 주목할 중첩대는 <strong>{conf_text}</strong> 입니다."},
        {"title": "5) 보조지표 동조 여부", "body": f"현재 추세 구조는 <strong>{trend_ctx['structure']}</strong>입니다. RSI는 <strong>{trend_ctx['rsi']:.1f}</strong>로 <strong>{trend_ctx['rsi_state']}</strong>, MACD는 <strong>{trend_ctx['macd_state']}</strong>입니다."},
        {"title": "6) 실전 매매 시나리오", "body": f"<strong>눌림 매수</strong>: <strong>{fmt_price(trade_plan['support1'])}{unit}</strong> 부근 재지지 확인 후 진입. <strong>돌파 매수</strong>: <strong>{fmt_price(trade_plan['breakout_entry'])}{unit}</strong> 상단 종가 안착 + 거래량 동반. <strong>목표가</strong>: 1차 <strong>{fmt_price(trade_plan['target1'])}{unit}</strong>, 2차 <strong>{fmt_price(trade_plan['target2'])}{unit}</strong>, 3차 <strong>{fmt_price(trade_plan['target3'])}{unit}</strong>"},
        {"title": "7) 매수/매도 시그널 업그레이드 해설", "body": f"현재 시그널은 <strong>{esc(trade_plan['action'])}</strong>이며, 실전 문구로 풀면 <strong>{esc(trade_plan['tactical'])}</strong> 입니다."},
        {"title": "8) 차트 하단 기술적 해설", "body": "피보나치 0.236은 매우 얕은 되돌림, 0.382는 첫 확인선, 0.500은 심리적 균형점, 0.618은 핵심 황금비, 0.786은 구조 반전 직전의 마지막 확인선입니다."},
    ]

def select_fibonacci_template(main_fib: Dict) -> Dict:
    direction = str(main_fib["swing"].get("direction", "up"))
    if direction == "up":
        return {"name": "상승형 템플릿", "summary": "저점에서 고점까지 상승한 뒤 되돌림 구간을 분석하는 구조입니다.", "start_label": "1) 최초로 상승이 시작된 자리", "turn_label": "2) 되돌림이 시작되는 자리"}
    return {"name": "하락형 템플릿", "summary": "고점에서 저점까지 하락한 뒤 반등 되돌림 구간을 분석하는 구조입니다.", "start_label": "1) 최초로 하락이 시작된 자리", "turn_label": "2) 되돌림이 시작되는 자리"}

# ══════════════════════════════════════════════════════════════════════
# CHART HELPERS
# ══════════════════════════════════════════════════════════════════════

def compute_label_layout(items: List[Dict], y_min: float, y_max: float, chart_px: int = 560, min_gap_px: int = 6) -> List[Dict]:
    """우측 가격/레벨 라벨을 큰 금액→낮은 금액 순서로 위에서 아래로 나란히 정렬합니다.

    핵심 정책:
    - 가격값(y)이 큰 라벨은 항상 위쪽
    - 가격값(y)이 낮은 라벨은 항상 아래쪽
    - 실제 가격 위치를 고집하지 않고 오른쪽 rail의 세로 사다리에 균일하게 배치
    - yshift/label_y를 함께 계산하여 화살표는 실제 가격에서 정렬된 박스로 연결
    """
    if not items:
        return []
    span = max(float(y_max - y_min), 1e-9)
    tmp = []
    for idx, item in enumerate(items):
        try:
            yv = float(item.get("y", np.nan))
        except Exception:
            yv = np.nan
        if not np.isfinite(yv):
            continue
        px = (yv - y_min) / span * chart_px  # bottom-origin pixel coordinate
        fs = int(item.get("font_size", 9))
        tmp.append({**item, "_idx": idx, "_px": px, "_yval": yv, "_fs": fs})
    if not tmp:
        return []

    def h(it):
        return max(18.0, float(it.get("_fs", 9)) * 1.85 + 10.0)

    # 높은 금액 -> 낮은 금액 순서로 표시하기 위해 y값 내림차순 정렬
    desc = sorted(tmp, key=lambda z: float(z["_yval"]), reverse=True)
    n = len(desc)
    heights = [h(it) for it in desc]
    gap = float(min_gap_px)
    total_h = sum(heights) + gap * max(n - 1, 0)

    # rail 전체 높이에 들어가면 상단에서부터 차례로 붙이고, 남는 공간은 위/아래 균등 여백으로 둡니다.
    if n == 1:
        positions_top_origin = [chart_px / 2.0]
    elif total_h <= chart_px:
        top_margin = max(4.0, (chart_px - total_h) / 2.0)
        positions_top_origin = []
        cursor = top_margin
        for i in range(n):
            cursor += heights[i] / 2.0
            positions_top_origin.append(cursor)
            cursor += heights[i] / 2.0 + gap
    else:
        # 라벨이 너무 많으면 차트 높이 전체에 균일 분산
        top_min = heights[0] / 2.0
        top_max = chart_px - heights[-1] / 2.0
        positions_top_origin = list(np.linspace(top_min, top_max, n)) if top_max > top_min else [chart_px * (i + 0.5) / n for i in range(n)]

    # top-origin -> bottom-origin 변환
    positions_bottom_origin = [chart_px - p for p in positions_top_origin]

    for it, pos in zip(desc, positions_bottom_origin):
        pos = float(np.clip(pos, h(it) / 2.0, chart_px - h(it) / 2.0))
        it["yshift"] = int(round(float(it["_px"]) - pos))
        it["label_y"] = float(y_min + (pos / max(chart_px, 1)) * span)
        it["_adj"] = pos

    by_idx = {it["_idx"]: it for it in desc}
    return [by_idx[i] for i in sorted(by_idx)]

# [CHART_TITLE_SEARCH_FUNC] 차트제목검색: 공통 우측 가격/레벨 라벨 / 메인 차트 / Fibonacci Master
# [POSFUNC_PRICE_LABELS] 공통 우측 가격라벨 위치: add_price_labels(... x_pos=1.0)와 내부 ax/ay를 조정합니다.
# [CHART_TITLE_SEARCH_FUNC] 차트제목검색: 공통 우측 가격/레벨 라벨 / 메인 차트 / Fibonacci Master
# [POSFUNC_PRICE_LABELS] 공통 우측 가격라벨 위치: add_price_labels(... x_pos=1.0)와 내부 ax/ay를 조정합니다.
def add_price_labels(fig, items: List[Dict], y_min: float, y_max: float, row: int = 1, x_pos: float = 1.0, yref_name: Optional[str] = None):
    """우측 값 박스를 큰 금액에서 낮은 금액 순으로 위→아래 정렬하고 차트 끝선과 화살표로 연결합니다.

    - x=1.0, xref='x domain': 플롯 오른쪽 끝선
    - ax: 끝선에서 박스까지 오른쪽 픽셀 거리
    - ay: 실제 가격 위치에서 정렬된 박스까지의 위/아래 픽셀 거리
    """
    chart_px = (780 if row == 1 else 360)
    _texts = [str(it.get("text", "")) for it in (items or [])]
    _has_fib_labels = any(t.startswith("Fib") or t.startswith("확장") for t in _texts)
    # 메인차트는 겹침 방지를 위해 더 넓게, 피보나치는 박스간 여유를 충분히 둡니다.
    _label_gap_px = (24 if _has_fib_labels else (20 if row == 1 else 10))
    placed = compute_label_layout(
        items,
        y_min,
        y_max,
        chart_px=chart_px,
        min_gap_px=_label_gap_px,
    )
    yref = yref_name if yref_name is not None else ("y" if row == 1 else f"y{row}")

    # 오른쪽 rail 자동 확보. 박스는 x=1.0에서 ax 픽셀만큼 오른쪽으로 나갑니다.
    try:
        max_len = max([len(str(it.get("text", ""))) for it in placed] or [8])
        need_r = int(np.clip(112 + max_len * 5.8, 190, 380))
        m = fig.layout.margin or {}
        cur_l = int(getattr(m, "l", None) or (m.get("l", 45) if isinstance(m, dict) else 45))
        cur_r = int(getattr(m, "r", None) or (m.get("r", 24) if isinstance(m, dict) else 24))
        cur_t = int(getattr(m, "t", None) or (m.get("t", 80) if isinstance(m, dict) else 80))
        cur_b = int(getattr(m, "b", None) or (m.get("b", 55) if isinstance(m, dict) else 55))
        fig.update_layout(margin=dict(l=cur_l, r=max(cur_r, need_r), t=cur_t, b=cur_b))
    except Exception:
        pass

    for item in placed:
        label_text = str(item.get('text', ''))
        price_val = item.get('y', np.nan)
        try:
            hover_text = f"<b>{esc(label_text)}</b><br>가격/값: {float(price_val):,.0f}<br><span style='color:#9db4cf'>우측 라벨 상세값</span>"
        except Exception:
            hover_text = f"<b>{esc(label_text)}</b><br><span style='color:#9db4cf'>우측 라벨 상세값</span>"

        arrow_col = item.get("arrow_color", item.get("color", P["accent"]))
        is_fib_label = str(label_text).startswith("Fib") or str(label_text).startswith("확장")
        # 피보나치 박스는 차트 바로 옆에, 메인 라벨은 약간 더 오른쪽에 배치합니다.
        default_ax = 34 if is_fib_label else 112
        # 긴 텍스트는 약간 더 오른쪽으로 이동해 잘림을 방지합니다.
        default_ax += min(max(len(label_text) - 12, 0), 20) * (0.25 if is_fib_label else 1.25)
        arrow_ax = float(item.get("arrow_ax", default_ax))
        arrow_ay = float(item.get("yshift", 0))
        default_prefix = "◀ "
        fig.add_annotation(
            x=float(item.get("arrow_head_x", x_pos)), xref="x domain",
            y=item["y"], yref=yref,
            text=f"<b>{esc(item.get('label_prefix', default_prefix))}{esc(label_text)}</b>",
            showarrow=True, arrowhead=2, arrowsize=0.78, arrowwidth=1.15, arrowcolor=arrow_col,
            ax=arrow_ax, ay=arrow_ay,
            xanchor="left", yanchor="middle", align="left",
            hovertext=hover_text,
            hoverlabel=dict(bgcolor=item.get("bgcolor", "rgba(13,22,40,0.96)"), bordercolor=item.get("color", P["accent"]), font=dict(color=item.get("text_color", item.get("color", P["txt"]),), family=FONT_MONO)),
            bgcolor=item.get("bgcolor", "rgba(13,22,40,0.96)"), bordercolor=item.get("color", P["accent"]),
            borderwidth=item.get("border_width", 1.1), borderpad=2,
            font=dict(size=max(int(item.get("font_size", 9)), 10 if is_fib_label else int(item.get("font_size", 9))), color=item.get("text_color", item.get("color", P["txt"])), family=FONT_MONO)
        )


def _future_x_for_right_rail(index, frac: float = 0.055):
    """우측 레벨 박스를 데이터 x축 내부에 보이게 하기 위한 미래 x 좌표."""
    try:
        idx = pd.DatetimeIndex(index)
        if len(idx) < 2:
            return idx[-1]
        start = pd.Timestamp(idx[0]); last = pd.Timestamp(idx[-1])
        span = max((last - start).total_seconds(), 86400.0)
        return last + pd.Timedelta(seconds=span * frac)
    except Exception:
        try:
            return index[-1]
        except Exception:
            return None


def add_fibonacci_right_rail_labels(fig, label_items: List[Dict], y_min: float, y_max: float, df: pd.DataFrame, mobile: bool = False):
    """피보나치 전용 우측 레벨 박스 확산 배치.

    기존 paper x>1 방식은 Streamlit/Plotly clipping 상황에서 박스가 사라지고 선만 남을 수 있었습니다.
    이 함수는 x축을 아주 조금만 미래로 확장한 뒤, 그 내부 좌표에 Fib/확장 박스를 배치합니다.
    """
    try:
        if not label_items or df is None or df.empty:
            return fig, (df.index[-1] if df is not None and len(df.index) else None)
        placed = compute_label_layout(label_items, y_min, y_max, chart_px=(720 if not mobile else 520), min_gap_px=(34 if not mobile else 25))
        label_x = _future_x_for_right_rail(df.index, 0.040 if not mobile else 0.032)
        end_x = _future_x_for_right_rail(df.index, 0.075 if not mobile else 0.060)
        anchor_x = df.index[-1]
        for item in placed:
            try:
                label_text = str(item.get('text', ''))
                label_y = float(item.get('label_y', item.get('y')))
                y0 = float(item.get('y'))
                col = item.get('color', P['accent'])
                fig.add_shape(
                    type='line', xref='x', yref='y',
                    x0=anchor_x, y0=y0,
                    x1=label_x, y1=label_y,
                    line=dict(color=col, width=0.9),
                    layer='above',
                    row=1, col=1,
                )
                fig.add_annotation(
                    x=label_x, y=label_y, xref='x', yref='y',
                    text=f"<b>{esc(label_text)}</b>", showarrow=False,
                    xanchor='left', yanchor='middle', align='left',
                    font=dict(size=item.get('font_size', 9), color=item.get('text_color', '#ffffff'), family=FONT_MONO),
                    bgcolor=item.get('bgcolor', 'rgba(13,22,40,0.96)'),
                    bordercolor=col, borderwidth=item.get('border_width', 1.1), borderpad=2,
                    hovertext=f"<b>{esc(label_text)}</b><br>실제 레벨: {y0:,.0f}<extra></extra>",
                )
            except Exception:
                continue
        return fig, end_x
    except Exception:
        try:
            return fig, df.index[-1]
        except Exception:
            return fig, None


# [CHART_TITLE_SEARCH_FUNC] 차트제목검색: Fibonacci Master / 피보나치 핵심 반응 요약
# [POSFUNC_FIB_CALLOUT] 공통 피보 콜아웃 기본 오프셋: add_fib_callout(... ax=40, ay=-40)을 조정합니다.
def add_fib_callout(fig, x, y, text, ax=40, ay=-40):
    # [CHART_TITLE_SEARCH: 피보나치 핵심 반응 요약 / Fibonacci Master] 아래 [BOXPOS_005] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
    # [BOXPOS_005_FIB_add_fib_callout] 공통: 피보나치 레벨 콜아웃 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
    fig.add_annotation(x=x, y=y, xref="x", yref="y", text=f"<b>{esc(text)}</b>", showarrow=True,
        arrowhead=2, arrowwidth=1.6, arrowsize=1, arrowcolor="rgba(0,0,0,0.75)", ax=ax, ay=ay,
        font=dict(size=11, color="#111111", family=FONT_MONO), bgcolor="rgba(255,248,196,0.95)",
        bordercolor="rgba(0,0,0,0.55)", borderwidth=1.2, borderpad=5)

def volume_profile(df: pd.DataFrame, bins: int = 28) -> Tuple[pd.DataFrame, float]:
    if df.empty or len(df) < 5:
        return pd.DataFrame(columns=["low", "high", "volume"]), np.nan
    prices = df["Close"].astype(float)
    vols = df["Volume"].astype(float).fillna(0)
    mn, mx = float(prices.min()), float(prices.max())
    if np.isclose(mn, mx):
        return pd.DataFrame([{"low": mn, "high": mx, "volume": float(vols.sum())}]), mn
    edges = np.linspace(mn, mx, bins + 1)
    inds = np.clip(np.digitize(prices, edges, right=True), 1, len(edges) - 1)
    rows = []
    for i in range(1, len(edges)):
        rows.append({"low": float(edges[i - 1]), "high": float(edges[i]), "volume": float(vols[inds == i].sum())})
    vp = pd.DataFrame(rows)
    if vp.empty:
        return vp, np.nan
    poc_idx = int(vp["volume"].idxmax())
    poc = float((vp.loc[poc_idx, "low"] + vp.loc[poc_idx, "high"]) / 2)
    return vp, poc

def support_resistance(close: pd.Series, n: int = 5, tol: float = 0.02) -> List[Tuple[str, float, pd.Timestamp]]:
    vals = close.values.astype(float)
    if len(vals) < n * 2 + 3:
        return []
    peaks = detect_local_extrema(vals, order=n, mode="max")
    troughs = detect_local_extrema(vals, order=n, mode="min")
    levels = [("R", float(vals[i]), close.index[i]) for i in peaks] + [("S", float(vals[i]), close.index[i]) for i in troughs]
    levels = sorted(levels, key=lambda x: x[1])
    merged: List[Tuple[str, float, pd.Timestamp]] = []
    for typ, price, dt in levels:
        if merged and abs(price - merged[-1][1]) / (merged[-1][1] + 1e-9) < tol:
            prev_typ, prev_price, _ = merged[-1]
            merged[-1] = (prev_typ, (prev_price + price) / 2, dt)
        else:
            merged.append((typ, price, dt))
    return merged

def pick_sr_levels(levels: List[Tuple[str, float, pd.Timestamp]], cp: float, max_levels: int = 6, min_gap_ratio: float = 0.006) -> List[Tuple[str, float, pd.Timestamp]]:
    if not levels:
        return []
    below = sorted([x for x in levels if x[1] <= cp], key=lambda x: abs(cp - x[1]))
    above = sorted([x for x in levels if x[1] > cp], key=lambda x: abs(cp - x[1]))
    candidates = below[:max_levels // 2] + above[:max_levels // 2]
    if len(candidates) < max_levels:
        rest = sorted(levels, key=lambda x: abs(cp - x[1]))
        for x in rest:
            if x not in candidates:
                candidates.append(x)
            if len(candidates) >= max_levels:
                break
    chosen: List[Tuple[str, float, pd.Timestamp]] = []
    for lvl in sorted(candidates, key=lambda x: abs(cp - x[1])):
        if all(abs(lvl[1] - c[1]) / (cp + 1e-9) >= min_gap_ratio for c in chosen):
            chosen.append(lvl)
        if len(chosen) >= max_levels:
            break
    return sorted(chosen, key=lambda x: x[1])

def pivot_points(df: pd.DataFrame) -> Dict[str, float]:
    if len(df) < 2:
        return {}
    h = float(df["High"].iloc[-2])
    l = float(df["Low"].iloc[-2])
    c = float(df["Close"].iloc[-2])
    pp = (h + l + c) / 3
    return {"PP": pp, "R1": 2 * pp - l, "R2": pp + (h - l), "S1": 2 * pp - h, "S2": pp - (h - l)}


# [CHART_TITLE_SEARCH_FUNC] 차트제목검색: 공통 서브차트 행 배너 / 메인 차트 / Fibonacci Master / 엘리트 마스터 전용 종합 지표 차트 / 엘리어트 프랙탈 멀티사이클 차트
# [POSFUNC_ROW_BANNER] 모든 서브차트 행 배너 위치: add_row_banner() 내부 x=0.006, y=top, yshift=-4를 조정합니다.
def add_row_banner(fig, axis_name: str, title: str, items: List[Tuple[str, str]], period_text: str, font_size: Optional[int] = None):
    # 초보자 안내:
    # - title: 서브차트 왼쪽 상단 제목
    # - items: 범례 목록 [(이름, 색상), ...]
    # - period_text: 제목 오른쪽에 붙는 기간/설명 문구
    # - 아래 x=, y= 값은 박스 위치 / font size는 글자 크기 / bgcolor는 배경색입니다.
    """각 서브차트 상단 내부에 차트명/범례 배너를 표시합니다.

    기존에는 차트 사이 간격이 좁아 y축 제목이나 범례가 겹치면서 잘 보이지 않았습니다.
    배너를 각 subplot 영역의 '상단 안쪽'에 고정해 차트별 레이블이 항상 보이도록 합니다.
    """
    try:
        top = fig.layout[axis_name].domain[1]
    except Exception:
        top = 1.0
    legend_line = "  ".join([f"<span style='color:{c}'>●</span> {esc(t)}" for t, c in items]) if items else ""
    sub_line = f" <span style='color:{P['txt3']};font-size:10px;'>({esc(period_text)})</span>" if period_text else ""
    text = f"<b>{esc(title)}</b>{sub_line}" + (f"<br>{legend_line}" if legend_line else "")
    # [CHART_TITLE_SEARCH: 공통 서브차트 행 배너 / 메인 차트 / Fibonacci Master / 🎓 엘리트 마스터 전용 종합 지표 차트 / 엘리어트 프랙탈 멀티사이클 차트] 아래 [BOXPOS_006] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
    # [BOXPOS_006_COMMON_add_row_banner] 공통: 서브차트 행 제목·범례 배너 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
    fig.add_annotation(
        x=0.006, xref="paper", y=top, yref="paper", yshift=-4,
        text=text,
        showarrow=False, xanchor="left", yanchor="top",
        # 배너 글자 설정: size를 키우면 제목/범례 글자가 커집니다.
        font=dict(family=FONT_MONO, size=(font_size or UI_TUNE['LEGEND_FONT_SIZE']), color=P["txt"]),
        align="left",
        # 배너 박스 스타일: 배경색 / 테두리색 / 두께 / 내부 여백
        bgcolor=UI_TUNE['BANNER_BG'], bordercolor=UI_TUNE['BANNER_BORDER'], borderwidth=UI_TUNE['BANNER_BORDER_WIDTH'], borderpad=UI_TUNE['BANNER_PAD_PC'],
        opacity=0.98,
    )





# [CHART_TITLE_SEARCH_FUNC] 차트제목검색: 공통 차트 전체 제목·범례 배너 / 메인 차트 / Fibonacci Master / 대표 패턴 차트
# [POSFUNC_FIGURE_BANNER] 차트 전체 제목/범례 배너 위치: add_figure_banner()의 x/y 또는 UI_TUNE BANNER_X/BANNER_Y를 조정합니다.
def add_figure_banner(fig, title: str, items: Optional[List[Tuple[str, str]]] = None, note: str = "", x: Optional[float] = None, y: Optional[float] = None, font_size: Optional[int] = None, mobile: bool = False, compact: bool = False, max_items_per_line: Optional[int] = None, title_max_chars: Optional[int] = None, note_max_chars: Optional[int] = None):
    # 초보자 안내:
    # - title: 차트의 메인 제목
    # - items: 제목 아래에 나오는 범례
    # - note: 제목 옆 또는 아래에 붙는 보조 설명
    # - x, y: 배너 위치 (0~1 비율, 왼쪽 위 기준)
    # - font_size: 제목 글자 크기
    # - mobile=True면 모바일에서 자동 축약 처리
    # - title_max_chars / note_max_chars: 글자가 너무 길 때 잘라내는 최대 길이
    """단일 차트/비서브플롯 차트용 좌측 상단 공통 제목·범례 배너.

    - 모바일 자동 축약
    - 범례 자동 줄바꿈
    - 긴 제목/보조문구 자동 생략
    - 차트 겹침을 줄이기 위한 배포용 폴리싱 버전
    """
    try:
        raw_items = items or []
        x = UI_TUNE['BANNER_X'] if x is None else x
        y = UI_TUNE['BANNER_Y'] if y is None else y
        font_size = UI_TUNE['LEGEND_FONT_SIZE'] if font_size is None else font_size
        compact = compact or mobile
        # 범례를 한 줄에 몇 개까지 보여줄지 설정
        max_per_line = max_items_per_line or (UI_TUNE['MOBILE_MAX_ITEMS_PER_LINE'] if mobile else UI_TUNE['PC_MAX_ITEMS_PER_LINE'])
        # 제목이 너무 길면 잘라내는 최대 글자 수
        title_limit = title_max_chars or (UI_TUNE['MOBILE_TITLE_MAX_CHARS'] if mobile else UI_TUNE['PC_TITLE_MAX_CHARS'])
        # 보조 설명(note)이 너무 길면 잘라내는 최대 글자 수
        note_limit = note_max_chars or (UI_TUNE['MOBILE_NOTE_MAX_CHARS'] if mobile else UI_TUNE['PC_NOTE_MAX_CHARS'])

        def _shorten_label(s: str) -> str:
            s = str(s)
            mapping = {
                '일목 전환선': '전환선', '일목 기준선': '기준선', '선행스팬1': '선행1', '선행스팬2': '선행2',
                '후행스팬': '후행', '거래량': 'Vol', '평균 거래량': 'Vol20', '단순보유': 'B&H',
                '퀀트전략': '전략', '매수/매도': '신호', '상승파동': '상승', '조정파동': '조정',
                '하위파동': '하위', '확장목표': '목표', '외인일별/누적': '외인', '기관일별/누적': '기관',
                '개인일별/누적': '개인', '스마트머니 누적': '스마트머니', '현재가 위치': '현재위치',
                '52주 저점': '52주 저', '52주 고점': '52주 고', '기술분석 전용 차트': '기술분석 차트',
                '백테스트 성과 곡선': '백테스트', '연간 실적 추이': '연간 실적', 'Multi-Cycle Fractal Model': 'Fractal Model'
            }
            for k, v in mapping.items():
                s = s.replace(k, v)
            return s

        def _ellipsize(s: str, limit: int) -> str:
            s = str(s)
            return s if len(s) <= limit else s[:max(1, limit - 1)] + '…'

        items2 = [(_shorten_label(t) if compact else str(t), c) for t, c in raw_items]
        lines = []
        for i in range(0, len(items2), max_per_line):
            chunk = items2[i:i+max_per_line]
            lines.append("  ".join([f"<span style='color:{c}'>●</span> {esc(t)}" for t, c in chunk]))
        legend_block = "<br>".join(lines) if lines else ""

        title_text = _shorten_label(title) if compact else str(title)
        note_text = _shorten_label(note) if (compact and note) else str(note or '')
        title_text = _ellipsize(title_text, title_limit)
        note_text = _ellipsize(note_text, note_limit) if note_text else ''

        # 보조 설명 글자 크기
        note_font = 9 if mobile else 10
        # 제목 글자 크기
        title_font = max(9, font_size - (1 if mobile else 0))
        note_line = f" <span style='color:{P['txt3']};font-size:{note_font}px;'>({esc(note_text)})</span>" if note_text else ""
        text = f"<b>{esc(title_text)}</b>{note_line}" + (f"<br>{legend_block}" if legend_block else "")
        # [CHART_TITLE_SEARCH: 공통 차트 제목·범례 배너 / 메인 차트 / Fibonacci Master / 대표 패턴 차트] 아래 [BOXPOS_007] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
        # [BOXPOS_007_COMMON_add_figure_banner] 공통: 차트 전체 제목·범례 배너 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
        fig.add_annotation(
            # 배너 위치: x는 좌우, y는 상하 위치 (0~1 비율)
            x=x, xref="paper", y=y, yref="paper",
            text=text, showarrow=False,
            xanchor="left", yanchor="top", align="left",
            font=dict(family=FONT_MONO, size=title_font, color=P["txt"]),
            # 배너 배경색/테두리색/테두리 두께/안쪽 여백
            bgcolor=UI_TUNE['BANNER_BG'], bordercolor=UI_TUNE['BANNER_BORDER'], borderwidth=UI_TUNE['BANNER_BORDER_WIDTH'], borderpad=(UI_TUNE['BANNER_PAD_MOBILE'] if mobile else UI_TUNE['BANNER_PAD_PC']),
            opacity=0.97,
        )
    except Exception:
        return fig
    return fig

# [CHART_TITLE_SEARCH_FUNC] 차트제목검색: 공통 현재가·현재지표 박스 / 메인 차트 / Fibonacci Master / 엘리트 마스터 전용 종합 지표 차트
# [POSFUNC_CURRENT_MARKER] 모든 현재가/현재지표 박스 기본 위치: top_x/top_y, xanchor/yanchor를 조정합니다. 특정 차트만 바꾸려면 호출부 label을 검색하세요.
def add_current_position_marker(fig, x, y, row: int = 1, col: int = 1, label: str = "현재 위치", yref: Optional[str] = None, color: Optional[str] = None, price_fmt: str = ",.0f", opinion: Optional[str] = None, compact_note: Optional[str] = None, secondary_y: Optional[bool] = None):
    """모든 차트에 공통으로 현재 위치를 점·수평선·풍선으로 표시합니다.

    opinion을 넘기면 마우스 hover 및 주석 hover에 전문가 의견/기술적 심층 분석을 함께 제공합니다.
    """
    try:
        c = color or P["accent"]
        yref_name = yref if yref else ("y" if row == 1 else f"y{row}")
        opinion_html = str(opinion or "").replace("\n", "<br>")
        note = compact_note or (re.sub(r"<[^>]+>", "", opinion_html).split(".")[0][:42] if opinion_html else "")
        try:
            fig.add_hline(y=float(y), line_color="rgba(99,179,237,0.42)", line_width=1.2, line_dash="dash", row=row, col=col, secondary_y=secondary_y)
        except Exception:
            fig.add_hline(y=float(y), line_color="rgba(99,179,237,0.42)", line_width=1.2, line_dash="dash", row=row, col=col)
        hover = f"<b>{esc(label)}</b><br>일시: %{{x}}<br>값: %{{y:{price_fmt}}}"
        if opinion_html:
            hover += f"<br><br><b>전문가 의견</b><br>{opinion_html}"
        hover += "<extra></extra>"
        marker_trace = go.Scatter(
            x=[x], y=[y], mode="markers",
            marker=dict(symbol="circle", size=13, color=c, line=dict(color="#ffffff", width=1.8)),
            text=["NOW"], textposition="top center",
            textfont=dict(size=10, color=c, family=FONT_MONO),
            hovertemplate=hover,
            showlegend=False, name=label,
        )
        try:
            fig.add_trace(marker_trace, row=row, col=col, secondary_y=secondary_y)
        except Exception:
            fig.add_trace(marker_trace, row=row, col=col)
        ann_text = f"<b>📍 {esc(label)}</b><br>{float(y):{price_fmt}}"
        if note:
            ann_text += f"<br><span style='font-size:9px;color:#9db4cf'>{esc(note)}</span>"
        # 현재가/현재 위치 박스는 차트 본문을 가리지 않도록 차트 상단 오른쪽 구석에 고정 배치
        top_y = 1.01 if row == 1 else 1.06
        top_x = 0.96
        # [CHART_TITLE_SEARCH: 공통 현재가·현재지표 박스 / 메인 차트 / Fibonacci Master / 🎓 엘리트 마스터 전용 종합 지표 차트 / 엘리어트 프랙탈 멀티사이클 차트] 아래 [BOXPOS_008] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
        # [BOXPOS_008_COMMON_add_current_position_marker] 공통: 현재가/현재 지표 위치 박스 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
        fig.add_annotation(
            x=top_x, y=top_y, xref="paper", yref="paper",
            text=ann_text,
            hovertext=(f"<b>{esc(label)} 현재위치 심층 분석</b><br>{opinion_html}" if opinion_html else None),
            showarrow=False,
            xanchor="right", yanchor="top",
            font=dict(size=10, color=c, family=FONT_MONO),
            bgcolor="rgba(5,9,17,0.94)", bordercolor=c, borderwidth=1.2, borderpad=4,
        )
    except Exception:
        return fig
    return fig


def build_current_position_opinion(df: Optional[pd.DataFrame], ind: Optional[Dict], panel: str = "price", value: Optional[float] = None) -> str:
    """차트별 현재 위치에 대한 짧지만 실전적인 전문가 의견/심층 분석 문구."""
    try:
        if ind is None:
            return "현재값 기준 위치를 표시합니다. 추가 지표 데이터가 부족해 정밀 의견은 제한됩니다."
        close = ind.get("close")
        price = float(close.iloc[-1]) if close is not None and len(close) else (float(value) if value is not None else np.nan)
        ma20 = float(ind.get("ma20", close).iloc[-1]) if close is not None and "ma20" in ind else np.nan
        ma60 = float(ind.get("ma60", close).iloc[-1]) if close is not None and "ma60" in ind else np.nan
        ema200 = float(ind.get("ema200", close).iloc[-1]) if close is not None and "ema200" in ind else np.nan
        rsi = float(ind.get("rsi", pd.Series([np.nan])).iloc[-1]) if "rsi" in ind else np.nan
        macd = float(ind.get("macd", pd.Series([np.nan])).iloc[-1]) if "macd" in ind else np.nan
        sig = float(ind.get("signal", pd.Series([np.nan])).iloc[-1]) if "signal" in ind else np.nan
        adx = float(ind.get("adx", pd.Series([np.nan])).iloc[-1]) if "adx" in ind else np.nan
        vr = float(ind.get("vol_ratio", pd.Series([np.nan])).replace([np.inf, -np.inf], np.nan).fillna(1).iloc[-1]) if "vol_ratio" in ind else np.nan
        mfi = float(ind.get("mfi", pd.Series([np.nan])).iloc[-1]) if "mfi" in ind else np.nan
        st_dir = int(ind.get("trend_dir", pd.Series([1])).iloc[-1]) if "trend_dir" in ind else (1 if np.isfinite(ma20) and price >= ma20 else -1)
        panel_l = str(panel).lower()
        trend_txt = "정배열 우위" if np.isfinite(ma20) and np.isfinite(ma60) and price > ma20 > ma60 else "역배열/방어 우위" if np.isfinite(ma20) and np.isfinite(ma60) and price < ma20 < ma60 else "혼조·확인 필요"
        macd_txt = "상방 모멘텀" if np.isfinite(macd) and np.isfinite(sig) and macd > sig else "하방 모멘텀" if np.isfinite(macd) and np.isfinite(sig) else "MACD 확인 제한"
        rsi_txt = "과열권" if np.isfinite(rsi) and rsi >= 70 else "과매도권" if np.isfinite(rsi) and rsi <= 30 else "중립/추세권" if np.isfinite(rsi) else "RSI 확인 제한"
        vol_txt = f"거래량 {vr:.2f}배" if np.isfinite(vr) else "거래량 확인 제한"
        if panel_l in ["price", "main", "ichimoku", "pattern", "elliott"]:
            bias = "매수 우위 유지" if price > ma20 and st_dir > 0 and macd > sig else "방어/비중축소 우선" if price < ma20 and macd < sig else "중립 관찰"
            return f"판정: {bias}. 구조는 {trend_txt}, RSI는 {rsi_txt}, MACD는 {macd_txt}입니다. 현재가는 MA20·SuperTrend·EMA200 대비 위치를 기준으로 추세 지속/훼손을 판단해야 하며, {vol_txt}가 동반될 때 신뢰도가 높아집니다."
        if panel_l in ["volume", "vol"]:
            return f"거래량 현재 위치는 {vol_txt}입니다. 가격 상승과 함께 1.2배 이상이면 추세 확인, 하락봉에서 급증하면 물량 출회로 해석합니다."
        if panel_l in ["dmi", "adx"]:
            pdi = float(ind.get("plus_di", pd.Series([np.nan])).iloc[-1]) if "plus_di" in ind else np.nan
            mdi = float(ind.get("minus_di", pd.Series([np.nan])).iloc[-1]) if "minus_di" in ind else np.nan
            dmi_bias = "+DI 우위" if np.isfinite(pdi) and np.isfinite(mdi) and pdi > mdi else "-DI 우위" if np.isfinite(pdi) and np.isfinite(mdi) else "DMI 혼조"
            strength = "강한 추세" if np.isfinite(adx) and adx >= 25 else "추세 형성 중" if np.isfinite(adx) and adx >= 18 else "약추세/박스권"
            return f"DMI 현재 위치는 {dmi_bias}, ADX {adx:.1f}로 {strength}입니다. +DI가 -DI 위에서 ADX가 상승하면 추세 추종, -DI 우위에서는 반등 매도/방어가 유리합니다."
        if panel_l in ["cci", "bi"]:
            cci_val = float(value) if value is not None and np.isfinite(value) else np.nan
            zone = "강세 돌파권" if np.isfinite(cci_val) and cci_val >= 100 else "약세 침체권" if np.isfinite(cci_val) and cci_val <= -100 else "중립 회복권"
            return f"CCI 현재 위치는 {zone}입니다. BI 수급선이 동반 상승하면 단기 매수 신뢰도가 높고, CCI 100선 재이탈은 단기 과열 해소/익절 신호로 봅니다."
        if panel_l in ["macd", "rsi", "momentum"]:
            return f"모멘텀 현재 위치는 RSI {rsi:.1f}({rsi_txt}), MACD는 {macd_txt}입니다. RSI 50 위와 MACD Signal 상회가 동시에 유지되면 상승 지속, 둘 중 하나가 꺾이면 분할익절/관망이 필요합니다."
        if panel_l in ["squeeze"]:
            sq = bool(ind.get("sqz_on", pd.Series([False])).iloc[-1]) if "sqz_on" in ind else False
            val = float(ind.get("sqz_val", pd.Series([0])).fillna(0).iloc[-1]) if "sqz_val" in ind else 0.0
            return f"스퀴즈 현재 위치는 {'압축 ON' if sq else '압축 해제'}이며 모멘텀 값은 {val:.2f}입니다. 압축 해제 후 0선 위면 상방 확장, 0선 아래면 하방 가속에 주의합니다."
        return f"현재 위치 기준 분석: {trend_txt}, {rsi_txt}, {macd_txt}, {vol_txt}. 단일 지표보다 가격·거래량·모멘텀 동조 여부를 우선 확인하세요."
    except Exception as e:
        return f"현재 위치를 표시합니다. 심층 분석 생성 중 일부 데이터 제한이 있습니다: {e}"


def add_series_current_marker(fig, df: pd.DataFrame, series, row: int, label: str, panel: str, ind: Optional[Dict] = None, color: Optional[str] = None, price_fmt: str = ",.1f", col: int = 1, secondary_y: Optional[bool] = None, yref: Optional[str] = None):
    """각 subplot 시리즈의 마지막 값을 현재 위치로 표시하고 전문가 의견을 hover/주석에 연결."""
    try:
        if df is None or df.empty or series is None:
            return fig
        ser = pd.Series(series).reindex(df.index) if not isinstance(series, pd.Series) else series.reindex(df.index)
        ser = pd.to_numeric(ser, errors="coerce").dropna()
        if ser.empty:
            return fig
        x = ser.index[-1]
        y = float(ser.iloc[-1])
        opinion = build_current_position_opinion(df, ind, panel=panel, value=y)
        return add_current_position_marker(fig, x, y, row=row, col=col, label=label, yref=yref, color=color or P["accent"], price_fmt=price_fmt, opinion=opinion, secondary_y=secondary_y)
    except Exception:
        return fig


def build_chart_action_cockpit(df: pd.DataFrame, ind: Dict, main_fib: Optional[Dict] = None) -> Dict:
    """최신 HTS/TradingView식 복합 체크리스트를 한 문장 액션으로 압축합니다."""
    try:
        close = ind["close"].astype(float)
        price = float(close.iloc[-1]); prev = float(close.iloc[-2]) if len(close) > 1 else price
        rsi = float(ind.get("rsi", pd.Series([50], index=df.index)).iloc[-1])
        macd = float(ind.get("macd", pd.Series([0], index=df.index)).iloc[-1]); sig = float(ind.get("signal", pd.Series([0], index=df.index)).iloc[-1])
        adx = float(ind.get("adx", pd.Series([0], index=df.index)).iloc[-1])
        vr = float(ind.get("vol_ratio", pd.Series([1], index=df.index)).replace([np.inf,-np.inf], np.nan).fillna(1).iloc[-1])
        ma20 = float(ind.get("ma20", close).iloc[-1]); ma60 = float(ind.get("ma60", close).iloc[-1]); ema200 = float(ind.get("ema200", close).iloc[-1])
        st_dir = int(ind.get("trend_dir", pd.Series([1], index=df.index)).iloc[-1]) if "trend_dir" in ind else (1 if price >= ma20 else -1)
        sqz_on = bool(ind.get("sqz_on", pd.Series([False], index=df.index)).fillna(False).iloc[-1]) if "sqz_on" in ind else False
        sqz_val = float(ind.get("sqz_val", pd.Series([0], index=df.index)).fillna(0).iloc[-1]) if "sqz_val" in ind else 0.0
        mfi = float(ind.get("mfi", pd.Series([50], index=df.index)).fillna(50).iloc[-1]) if "mfi" in ind else 50.0
        bull = 0; bear = 0; reasons = []
        if price > ma20 > ma60: bull += 18; reasons.append("MA20>MA60 정배열")
        elif price < ma20 < ma60: bear += 18; reasons.append("MA20<MA60 역배열")
        if price > ema200: bull += 8
        else: bear += 8
        if macd > sig: bull += 14; reasons.append("MACD 상방")
        else: bear += 14; reasons.append("MACD 하방")
        if 45 <= rsi <= 68: bull += 10; reasons.append(f"RSI {rsi:.1f} 건강")
        elif rsi >= 74: bear += 12; reasons.append(f"RSI {rsi:.1f} 과열")
        elif rsi <= 32: bull += 6; reasons.append(f"RSI {rsi:.1f} 과매도 반등권")
        if st_dir > 0: bull += 12; reasons.append("SuperTrend 매수")
        else: bear += 12; reasons.append("SuperTrend 매도")
        if adx >= 22 and price >= ma20: bull += 8
        elif adx >= 22 and price < ma20: bear += 8
        if vr >= 1.25 and price >= prev: bull += 8; reasons.append(f"거래량 {vr:.1f}배")
        elif vr >= 1.25 and price < prev: bear += 8; reasons.append(f"하락거래량 {vr:.1f}배")
        if sqz_on: reasons.append("스퀴즈 압축: 돌파 대기")
        elif sqz_val > 0: bull += 5
        elif sqz_val < 0: bear += 5
        if mfi >= 80: bear += 5
        elif mfi <= 25: bull += 5
        if main_fib and isinstance(main_fib, dict):
            try:
                ext_up = main_fib.get("ext_up", {}) or {}
                fib_127 = float(ext_up.get(1.272, np.nan))
                if np.isfinite(fib_127) and price > fib_127: bull += 4
            except Exception:
                pass
        total = bull - bear
        if total >= 26:
            action, color, icon = "공격 매수/보유", P["up"], "🟢"
            detail = "분할매수 후 MA20·SuperTrend 이탈 전까지 추세 보유"
        elif total >= 10:
            action, color, icon = "눌림 매수 대기", "#00d4a8", "🟡"
            detail = "지지선·VWAP 재돌파 확인 시 진입, 추격은 절제"
        elif total <= -24:
            action, color, icon = "비중축소/방어", P["dn"], "🔴"
            detail = "반등 시 분할매도, 손절선과 전저점 이탈 여부 우선"
        elif total <= -10:
            action, color, icon = "관망/리스크 축소", "#ffd166", "🟠"
            detail = "반등 확인 전 신규매수 보류"
        else:
            action, color, icon = "중립 관망", P["accent"], "⚪"
            detail = "방향성 확인 후 대응"
        return {"action": action, "color": color, "icon": icon, "score": float(np.clip(50 + total, 0, 100)), "detail": detail, "reasons": reasons[:4]}
    except Exception as e:
        return {"action": "판정 보류", "color": P["accent"], "icon": "⚪", "score": 50.0, "detail": str(e), "reasons": []}



# [CHART_TITLE_SEARCH_FUNC] 차트제목검색: 메인 차트 / 지금 행동 액션 콕핏
# [POSFUNC_ACTION_COCKPIT] 지금 행동 박스 위치: add_action_cockpit_annotation() 내부 x/y를 조정합니다.
def add_action_cockpit_annotation(fig, decision: Dict, x: float = 0.985, y: float = 1.18):
    """차트 우측 상단에 지금 행동지침을 고정 표시합니다."""
    try:
        reasons = " · ".join(decision.get("reasons", [])) or "핵심 지표 혼조"
        text = (
            f"<b>{decision.get('icon','⚪')} 지금 행동: {esc(decision.get('action','중립'))}</b>"
            f"<br>종합점수 {float(decision.get('score',50)):.0f}/100"
            f"<br><span style='font-size:10px'>{esc(decision.get('detail',''))}</span>"
            f"<br><span style='color:#9db4cf;font-size:10px'>{esc(reasons)}</span>"
        )
        # [CHART_TITLE_SEARCH: 메인 차트 / 지금 행동 액션 콕핏] 아래 [BOXPOS_009] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
        # [BOXPOS_009_COMMON_add_action_cockpit_annotation] 공통/메인: 지금 행동 액션 콕핏 박스 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
        fig.add_annotation(
            x=0.84, y=1.015, xref="paper", yref="paper", text=text,
            showarrow=False, xanchor="right", yanchor="top", align="left",
            font=dict(size=11, color=decision.get("color", P["accent"]), family=FONT_MONO),
            bgcolor="rgba(5,9,17,0.95)", bordercolor=decision.get("color", P["accent"]),
            borderwidth=1.4, borderpad=7, opacity=0.98,
        )
    except Exception:
        pass
    return fig



# [CHART_TITLE_SEARCH_FUNC] 차트제목검색: 자동 재배치 엔진 / 메인 차트 / Fibonacci Master / 엘리트 마스터 전용 종합 지표 차트 / 패턴 차트
# [POSFUNC_AUTO_LAYOUT] 풍선 자동 재배치 엔진: 개별 x/y가 여기에서 최종 이동될 수 있습니다. x_slots_by_ref/top_slots/current box 부분도 함께 확인하세요.
def apply_smart_annotation_layout(fig, df: Optional[pd.DataFrame] = None, mobile: bool = False, reserve_right_rail: bool = True, chart_name: str = "chart"):
    # 초보자 안내:
    # - 이 함수는 말풍선, 현재가 라벨, 설명 박스가 겹치지 않게 자동으로 위치를 정리합니다.
    # - margin 값이 크면 차트 바깥 여백이 넓어집니다.
    # - reserve_right_rail 은 오른쪽 공간을 따로 남길지 여부입니다.
    # - 차트 오른쪽이 너무 비면, 이 함수 안의 r(오른쪽 여백) 값을 줄이면 됩니다.
    """박스 도움말 자동 밀어내기/간격 확장 엔진 v23.1.

    목적
    - 차트 위 박스 도움말이 캔들·지표·가로/세로 레이블을 가리지 않도록 위/아래 여백 공간을 확보합니다.
    - 박스 도움말끼리 세로로 겹치면 ay/y 위치를 자동 조정합니다.
    - subplot 사이 간격과 전체 margin/height를 늘려 레이블 충돌을 완화합니다.

    Plotly는 렌더링 후 실제 픽셀 박스 크기를 알 수 없으므로 텍스트 길이 기반의 보수적 추정치로 배치합니다.
    """
    try:
        anns = list(fig.layout.annotations) if getattr(fig.layout, "annotations", None) else []
        if not anns:
            return fig

        visible_anns = [a for a in anns if getattr(a, "visible", True) is not False]
        if not visible_anns:
            return fig

        def txt(a) -> str:
            try:
                return html.unescape(str(getattr(a, "text", "") or ""))
            except Exception:
                return str(getattr(a, "text", "") or "")

        def is_banner(a) -> bool:
            t = txt(a)
            return any(k in t for k in ["① ", "② ", "③ ", "④ ", "⑤ ", "⑥ ", "가격대별 매물대", "<b>매물대", "도움말 상세값"])

        def is_price_label(a) -> bool:
            t = txt(a)
            # 가격/레벨 라벨은 자동 풍선 재배치 대상에서 제외합니다.
            # Fib/확장 라벨이 data_boxes로 들어가면 박스가 우측으로 사라지고 화살표만 남을 수 있습니다.
            kws = ["POC", "VAH", "VAL", "지지", "저항", "중심", "현재가", "AVWAP", "MA", "VWAP", "Fib", "확장", "CPR", "전환", "기준", "ATR", "스탑"]
            if any(k in t for k in kws):
                return True
            xr = str(getattr(a, "xref", "")); x = getattr(a, "x", None)
            return (xr in ["paper", "x domain"] and isinstance(x, (int, float)) and float(x) >= 0.94 and any(k in t for k in kws))

        callouts = [a for a in visible_anns if not is_banner(a) and not is_price_label(a)]

        # v24.1 right-edge fix:
        # 기존 코드에는 data_boxes / paper_boxes 변수가 정의되지 않은 상태로 아래에서 사용되어
        # NameError가 발생했고, 그 결과 앞부분의 큰 margin만 적용된 뒤 레이아웃 정리가 중단됐습니다.
        # 차트 우측 공백을 만드는 원인 중 하나이므로, 실제 재배치 대상만 안전하게 분류합니다.
        # [AUTO_LAYOUT_TARGET_LIST] 자동 재배치 대상 분류: data_boxes/paper_boxes에 들어간 박스는 아래 x_slots/top_slots가 위치를 다시 바꿉니다.
        data_boxes = []
        paper_boxes = []
        for _a in callouts:
            _xr = str(getattr(_a, "xref", "") or "")
            _yr = str(getattr(_a, "yref", "") or "")
            _t = txt(_a)
            if _xr.startswith("x") and _yr.startswith("y") and bool(getattr(_a, "showarrow", False)):
                data_boxes.append(_a)
            elif _xr == "paper" and _yr == "paper" and any(_k in _t for _k in ["긴급 매수", "긴급 매도", "강력 매수", "전문가 판독"]):
                paper_boxes.append(_a)

        box_count = len([a for a in callouts if len(re.sub(r"<[^>]+>", "", txt(a))) >= 4])
        current_box_count = len([a for a in visible_anns if str(getattr(a, "xref", "")).startswith("x") and str(getattr(a, "yref", "")).startswith("y") and ("📍" in txt(a) or "현재" in txt(a) or "NOW" in txt(a))])
        layout_box_count = box_count + current_box_count
        if layout_box_count == 0:
            return fig

        # 1) 차트가 도움말을 밀어낼 수 있도록 좌/우/상/하 여백과 높이 확장
        try:
            m = fig.layout.margin or {}
            cur_l = int(getattr(m, "l", None) or (m.get("l", 45) if isinstance(m, dict) else 45))
            cur_r = int(getattr(m, "r", None) or (m.get("r", 90) if isinstance(m, dict) else 90))
            cur_t = int(getattr(m, "t", None) or (m.get("t", 80) if isinstance(m, dict) else 80))
            cur_b = int(getattr(m, "b", None) or (m.get("b", 55) if isinstance(m, dict) else 55))
            # 자동 여백 설정: 박스/주석이 겹치지 않도록 차트 바깥 공간을 확보합니다.
            # 오른쪽 공백이 너무 크면 아래 r 값을 줄이면 됩니다.
            # 차트별 오른쪽 여백 정책. 우측 레벨 라벨이 많은 메인/피보나치는 충분한 rail을 확보합니다.
            cname = str(chart_name or "").lower()
            if "fibonacci" in cname or "fib" in cname:
                right_min, right_cap = (300, 380) if not mobile else (190, 250)
            elif "main" in cname:
                right_min, right_cap = (180, 250) if not mobile else (115, 160)
            else:
                right_min, right_cap = (18, 48) if not mobile else (14, 30)
            fig.update_layout(margin=dict(
                l=max(cur_l, 60 if not mobile else 44),
                r=max(right_min, min(max(cur_r, right_min), right_cap)),
                t=max(cur_t, 0 if not mobile else 0),
                b=max(cur_b, 50 if not mobile else 80),
            ))
            if getattr(fig.layout, "height", None):
                # 박스가 차트 내부가 아니라 차트 사이 여백에 들어가도록 박스 수에 비례해 높이를 넉넉히 확장합니다.
                inc = min(560 if not mobile else 300, max(80, layout_box_count * (30 if not mobile else 18)))
                fig.update_layout(height=int(fig.layout.height) + inc)
        except Exception:
            pass

        # 2) v23.2: 우측 레일 방식은 차트를 작게 만들기 때문에 사용하지 않습니다.
        # x축 domain은 그대로 유지하고, 도움말은 위/아래 margin과 subplot 간격으로 밀어냅니다.

        # 3) subplot 간격 확대: 배너/도움말이 x/y tick label을 가리지 않도록 각 y-domain을 안쪽으로 축소
        try:
            yaxes = []
            for key in list(fig.layout):
                if re.match(r"yaxis\d*$", str(key)):
                    ya = getattr(fig.layout, key)
                    if hasattr(ya, "domain") and ya.domain is not None and len(ya.domain) == 2:
                        yaxes.append((key, float(ya.domain[0]), float(ya.domain[1])))
            if len(yaxes) >= 2:
                pad = min(0.028 if mobile else 0.040, (0.014 if mobile else 0.020) + layout_box_count * (0.0009 if mobile else 0.0012))
                for key, lo, hi in yaxes:
                    span = hi - lo
                    if span > pad * 3:
                        getattr(fig.layout, key).update(domain=[lo + pad, hi - pad])
        except Exception:
            pass

        # 날짜 → 차트 내 x 비율
        start_dt = pd.Timestamp(df.index[0]) if df is not None and not df.empty else None
        end_dt = pd.Timestamp(df.index[-1]) if df is not None and not df.empty else None
        total_sec = max((end_dt - start_dt).total_seconds(), 1.0) if start_dt is not None else 1.0

        def x_frac(a) -> float:
            xr = str(getattr(a, "xref", ""))
            x = getattr(a, "x", None)
            try:
                if xr == "paper":
                    return float(x)
                if start_dt is not None and x is not None:
                    return float((pd.Timestamp(x) - start_dt).total_seconds() / total_sec)
            except Exception:
                pass
            return 0.50

        # 4) 데이터 좌표 풍선: 각 subplot 내부가 아니라 '자기 차트 바로 위/아래의 빈 간격'에 배치합니다.
        #    사용자가 표기한 최적 위치 기준:
        #    - 가격/일목 박스: 가격 차트 하단과 DMI 차트 상단 사이의 빈 공간
        #    - DMI 박스: DMI 차트 하단과 CCI 차트 상단 사이의 빈 공간
        #    - CCI/BI 박스: CCI 차트 하단과 MACD 차트 상단 사이의 빈 공간
        #    - MACD 박스: MACD 차트 위쪽 빈 공간 또는 하단 여백
        #    이렇게 배치하면 캔들/지표선/X축 레이블을 직접 가리지 않습니다.
        def axis_name_from_ref(ref: str, xy: str = "y") -> str:
            ref = str(ref or xy)
            if ref == xy:
                return f"{xy}axis"
            n = re.sub(r"\D", "", ref)
            return f"{xy}axis{n}" if n else f"{xy}axis"

        def domain_for_yref(yref: str) -> Tuple[float, float]:
            try:
                ya = getattr(fig.layout, axis_name_from_ref(yref, "y"))
                dom = getattr(ya, "domain", None)
                if dom is not None and len(dom) == 2:
                    return float(dom[0]), float(dom[1])
            except Exception:
                pass
            return 0.0, 1.0

        # unique subplot domains, top -> bottom. secondary_y 축은 같은 domain이므로 병합합니다.
        unique_domains = []
        try:
            for key in list(fig.layout):
                if re.match(r"yaxis\d*$", str(key)):
                    ya = getattr(fig.layout, key)
                    dom = getattr(ya, "domain", None)
                    if dom is None or len(dom) != 2:
                        continue
                    lo, hi = round(float(dom[0]), 6), round(float(dom[1]), 6)
                    if hi <= lo:
                        continue
                    if not any(abs(lo - a) < 1e-5 and abs(hi - b) < 1e-5 for a, b in unique_domains):
                        unique_domains.append((lo, hi))
            unique_domains = sorted(unique_domains, key=lambda d: (d[0] + d[1]) / 2, reverse=True)
        except Exception:
            unique_domains = []

        def domain_index(lo: float, hi: float) -> int:
            if not unique_domains:
                return 0
            centers = [abs(((a + b) / 2) - ((lo + hi) / 2)) for a, b in unique_domains]
            return int(np.argmin(centers))

        # [AUTO_LAYOUT_Y_GAP] 데이터 풍선의 세로 위치 계산: target_gap_for_yref()의 y_fracs/inset을 조정하면 패널 사이 높이가 바뀝니다.
        def target_gap_for_yref(yref: str, idx_in_row: int) -> Tuple[float, bool]:
            lo, hi = domain_for_yref(yref)
            i = domain_index(lo, hi)
            # 아래 차트와의 간격. 마지막 차트는 하단 X축 레이블을 피하기 위해 위쪽 간격을 선호합니다.
            below = None
            if unique_domains and i < len(unique_domains) - 1:
                next_lo, next_hi = unique_domains[i + 1]
                if lo > next_hi:
                    below = (next_hi, lo)
            above = None
            if unique_domains and i > 0:
                prev_lo, prev_hi = unique_domains[i - 1]
                if prev_lo > hi:
                    above = (hi, prev_lo)
            # 가격/DMI/CCI는 아래 gap, 마지막/MACD는 위 gap 우선
            prefer_above = (unique_domains and i >= len(unique_domains) - 1) or str(yref) in ["y5", "y6", "y7"]
            gap = above if prefer_above and above else below if below else above
            if gap is None:
                # margin 영역 fallback. 그래도 차트 내부가 아닌 바깥쪽에 둡니다.
                if prefer_above:
                    gap = (hi, min(1.0, hi + (0.10 if not mobile else 0.07)))
                else:
                    gap = (max(0.0, lo - (0.10 if not mobile else 0.07)), lo)
            g0, g1 = float(gap[0]), float(gap[1])
            if g1 < g0:
                g0, g1 = g1, g0
            # 같은 gap에 여러 박스가 있으면 세로는 조금만 분산하고, 주로 x 위치로 분산합니다.
            y_fracs = [0.50, 0.36, 0.64, 0.24, 0.76]
            yf = y_fracs[idx_in_row % len(y_fracs)]
            # 박스가 gap 경계/X축 레이블에 붙지 않게 안쪽으로 제한
            target = g0 + (g1 - g0) * yf
            inset = min(max((g1 - g0) * 0.18, 0.010), 0.028)
            target = float(np.clip(target, g0 + inset, g1 - inset)) if (g1 - g0) > inset * 2 else (g0 + g1) / 2
            return target, prefer_above

        # [AUTO_LAYOUT_DATA_X_SLOTS] 데이터 좌표 풍선의 최종 가로 위치 배열: x_slots_by_ref의 0.60~0.88 값을 바꾸세요.
        x_slots_by_ref = {
            "y":  [0.80, 0.70, 0.88, 0.60, 0.76],
            "y2": [0.76, 0.66, 0.84, 0.58, 0.72],
            "y3": [0.78, 0.68, 0.86, 0.60, 0.74],
            "y4": [0.78, 0.68, 0.86, 0.60, 0.74],
            "y5": [0.78, 0.68, 0.86, 0.60, 0.74],
            "y6": [0.78, 0.68, 0.86, 0.60, 0.74],
            "y7": [0.78, 0.68, 0.86, 0.60, 0.74],
        }
        slots = {}
        for a in sorted(data_boxes, key=lambda z: (str(getattr(z, "yref", "")), x_frac(z))):
            try:
                xref = str(getattr(a, "xref", "x") or "x")
                yr = str(getattr(a, "yref", "y") or "y")
                idx = len(slots.setdefault(yr, []))
                slots[yr].append(a)
                xs = x_slots_by_ref.get(yr, [0.78, 0.68, 0.86, 0.60, 0.74])
                xf = xs[idx % len(xs)]
                cycle = idx // max(len(xs), 1)
                if cycle:
                    xf = float(np.clip(xf - 0.045 * cycle, 0.52, 0.90))
                target_y, prefer_above = target_gap_for_yref(yr, idx)
                a.update(
                    axref="paper",
                    ayref="paper",
                    ax=xf,
                    ay=target_y,
                    xanchor="center",
                    yanchor="middle",
                    align="center",
                    arrowwidth=1.05,
                    arrowsize=0.75,
                    arrowhead=2,
                    borderpad=max(int(getattr(a, "borderpad", 4) or 4), 5),
                    bgcolor=getattr(a, "bgcolor", None) or "rgba(5,9,17,0.94)",
                    opacity=min(float(getattr(a, "opacity", 1) or 1), 0.98),
                )
            except Exception:
                continue

        # 4-2) 현재위치 박스 전용 배치 v24: 차트 밖(우측 margin)으로 이동
        #      현재가/NOW 박스는 차트 구성요소·X축 레이블·일반 도움말을 가리지 않도록
        #      각 subplot의 y-domain 높이에 맞춰 우측 바깥 공간에 세로 정렬합니다.
        try:
            current_anns = []
            for a in visible_anns:
                t = txt(a)
                xr = str(getattr(a, "xref", ""))
                yr = str(getattr(a, "yref", ""))
                if xr.startswith("x") and yr.startswith("y") and ("📍" in t or "현재" in t or "NOW" in t):
                    current_anns.append(a)
            cur_slots = {}
            # subplot 내부 비율이 아니라, 해당 subplot domain 안에서 보기 좋은 세로 위치만 선택합니다.
        # [AUTO_LAYOUT_CURRENT_Y_SLOTS] 현재가/현재지표 박스의 패널 내부 세로 위치 배열: cur_y_slots 값을 바꾸세요.
            cur_y_slots = {
                "y":  [0.72, 0.55, 0.38],
                "y2": [0.64, 0.44, 0.80],
                "y3": [0.64, 0.44, 0.80],
                "y4": [0.64, 0.44, 0.80],
                "y5": [0.66, 0.46, 0.82],
                "y6": [0.66, 0.46, 0.82],
                "y7": [0.66, 0.46, 0.82],
            }
            # 모두 paper x>1.0에 배치: 차트 밖. 같은 패널에 여러 개면 오른쪽으로 2열 확장.
        # [AUTO_LAYOUT_CURRENT_OUTSIDE_X] 현재가/현재지표 박스를 차트 밖 오른쪽으로 보낼 때 쓰는 x 좌표. 차트 안쪽은 0.90~0.99, 바깥은 1.0 초과입니다.
            outside_x_slots = [1.018, 1.140] if not mobile else [1.010]
            for a in sorted(current_anns, key=lambda z: (str(getattr(z, "yref", "")), x_frac(z))):
                yr = str(getattr(a, "yref", "y") or "y")
                idx = len(cur_slots.setdefault(yr, []))
                cur_slots[yr].append(a)
                lo, hi = domain_for_yref(yr)
                ys = cur_y_slots.get(yr, [0.64, 0.44, 0.80])
                yf = ys[idx % len(ys)]
                row_cycle = idx // max(len(ys), 1)
                if row_cycle:
                    # 박스가 너무 많으면 같은 subplot domain 안에서 살짝 위/아래로 밀고, x열을 바꿉니다.
                    yf = float(np.clip(yf + (0.08 if idx % 2 == 0 else -0.08) * row_cycle, 0.20, 0.86))
                target_y = lo + (hi - lo) * yf
                outside_x = outside_x_slots[(idx // len(ys)) % len(outside_x_slots)]
                a.update(
                    axref="paper", ayref="paper",
                    ax=outside_x, ay=target_y,
                    xanchor="left", yanchor="middle", align="left",
                    arrowwidth=1.05, arrowsize=0.75, arrowhead=2,
                    arrowcolor=getattr(a, "bordercolor", None) or P["accent"],
                    borderpad=max(int(getattr(a, "borderpad", 4) or 4), 5),
                    bgcolor=getattr(a, "bgcolor", None) or "rgba(5,9,17,0.94)",
                    opacity=min(float(getattr(a, "opacity", 1) or 1), 0.98),
                )
        except Exception:
            pass

        # 5) paper 좌표 박스는 차트 안 우측이 아니라 상단 여백에 가로로 배치합니다.
        try:
            step_y = 0.080 if not mobile else 0.070
        # [AUTO_LAYOUT_PAPER_BOXES] paper 좌표 박스 최종 정렬: x=0.50, y=1.115... 값을 바꾸면 상단 박스 줄 위치가 바뀝니다.
            for i, a in enumerate(paper_boxes):
                a.update(
                    x=0.50,
                    y=1.115 + (i % 2) * 0.075 - (i // 2) * step_y,
                    xref="paper", yref="paper",
                    xanchor="center", yanchor="bottom", align="center",
                    showarrow=False,
                    borderpad=max(int(getattr(a, "borderpad", 5) or 5), 6),
                )
        except Exception:
            pass

        # 6) 범례/tick label 보호: 축 레이블 automargin 강제
        try:
            for key in list(fig.layout):
                if re.match(r"[xy]axis\d*$", str(key)):
                    getattr(fig.layout, key).update(automargin=True)
        except Exception:
            pass

    except Exception:
        return fig
    return fig



def add_expert_technical_overlays(fig, df: pd.DataFrame, ind: Dict, main_fib=None, touch_map=None, mobile: bool = False, show_sr_overlay: bool = True):
    """전문가형 차트 분석 표식 오버레이.

    유튜브/리서치 스타일 차트처럼 단순 보조지표만 그리는 것이 아니라
    최근 스윙, 추세선, 지지/저항 존, 거래량 폭발, 수급/피보 이벤트를
    캔들 위에 직접 표시합니다. 너무 과밀해지지 않도록 최근 120~180봉 중심으로 제한합니다.
    """
    try:
        if df is None or df.empty or len(df) < 30:
            return fig
        sub = df.tail(min(len(df), 180)).copy()
        cp = float(ind["close"].iloc[-1])
        atr = float(ind["atr"].iloc[-1]) if "atr" in ind else cp * 0.02
        atr = atr if np.isfinite(atr) and atr > 0 else cp * 0.02

        # 1) 핵심 스윙 고점/저점 마커
        try:
            pivots = build_pivot_candidates(sub, orders=(3, 5, 8))
            pivots = filter_pivots_for_krx(sub, pivots, is_kr=False)
        except Exception:
            pivots = []
        for pv in pivots:
            try:
                pv["date"] = sub.index[int(pv["idx"])]
            except Exception:
                pass
        recent_pivots = pivots[-8:] if pivots else []
        for pv in recent_pivots[-6:]:
            try:
                is_high = pv.get("type") == "H"
                dt = pv.get("date", sub.index[int(pv["idx"])])
                price = float(pv["price"])
                txt = f"{'고점 저항' if is_high else '저점 지지'}<br>{price:,.0f}"
                color = P["dn"] if is_high else P["up"]
                fig.add_trace(go.Scatter(
                    x=[dt], y=[price], mode="markers", text=["▼" if is_high else "▲"],
                    textposition="top center" if is_high else "bottom center",
                    marker=dict(size=9, color=color, line=dict(color="#ffffff", width=1.1)),
                    textfont=dict(color=color, size=12, family=FONT_MONO), showlegend=False,
                    hovertemplate=f"<b>{txt}</b><extra></extra>"), row=1, col=1)
            except Exception:
                continue

        # 2) 최근 추세선/채널: 고점 2개, 저점 2개 연결 후 현재까지 연장
        def _draw_trendline(points, name, color, dash="dash"):
            try:
                if len(points) < 2:
                    return
                p1, p2 = points[-2], points[-1]
                x1, x2 = int(p1["idx"]), int(p2["idx"])
                if x2 == x1:
                    return
                y1, y2 = float(p1["price"]), float(p2["price"])
                slope = (y2 - y1) / (x2 - x1)
                x_end = len(sub) - 1
                y_end = y2 + slope * (x_end - x2)
                fig.add_trace(go.Scatter(
                    x=[sub.index[x1], sub.index[x_end]], y=[y1, y_end], mode="lines",
                    line=dict(color=color, width=2.1, dash=dash), showlegend=False,
                    hovertemplate=f"<b>{name}</b><br>%{{y:,.0f}}<extra></extra>"), row=1, col=1)
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_010] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_010_MAIN__draw_trendline] 메인: 추세선 끝 라벨 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(
                    x=sub.index[x_end], y=y_end, xref="x", yref="y", text=f"<b>{name}</b>",
                    showarrow=False, xanchor="right", yanchor="bottom" if slope >= 0 else "top",
                    font=dict(size=10, color=color, family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.82)", bordercolor=color, borderwidth=1, borderpad=3)
            except Exception:
                pass
        highs = [p for p in recent_pivots if p.get("type") == "H"]
        lows = [p for p in recent_pivots if p.get("type") == "L"]
        _draw_trendline(highs, "저항 추세선", P["dn"], "dash")
        _draw_trendline(lows, "지지 추세선", P["up"], "dash")

        # 3) 매수 방어존 / 매물 저항존
        # 주의: 이 영역은 수평 박스/점선으로 보여서 사용자가 사이드바의 '지지/저항'을 껐을 때도
        # 남아 있으면 혼란을 줍니다. 따라서 show_sr_overlay=True일 때만 표시합니다.
        if show_sr_overlay:
            try:
                sr_raw = support_resistance(ind["close"].reindex(sub.index).dropna(), n=5, tol=0.018)
                sr_lvls = pick_sr_levels(sr_raw, cp, max_levels=2, min_gap_ratio=0.012)
                # 현재가에 가장 가까운 지지 1개, 저항 1개만 표시하여 과도한 수평선을 방지
                supports = [x for x in sr_lvls if x[0] == "S" and float(x[1]) <= cp]
                resists = [x for x in sr_lvls if x[0] == "R" and float(x[1]) >= cp]
                slim_lvls = []
                if supports:
                    slim_lvls.append(sorted(supports, key=lambda x: abs(cp - float(x[1])))[0])
                if resists:
                    slim_lvls.append(sorted(resists, key=lambda x: abs(cp - float(x[1])))[0])
                for typ, lvl, dt in slim_lvls:
                    lvl = float(lvl)
                    zone = max(atr * 0.22, cp * 0.0028)
                    if typ == "S":
                        fill = "rgba(255,77,109,0.045)"; line = "rgba(255,77,109,0.18)"; label = "매수 방어존"
                    else:
                        fill = "rgba(77,171,247,0.045)"; line = "rgba(77,171,247,0.18)"; label = "매물 저항존"
                    fig.add_hrect(y0=lvl - zone, y1=lvl + zone, fillcolor=fill, line_width=0.8,
                                  line_color=line, line_dash="dot", row=1, col=1)
                    if abs(cp - lvl) / (cp + 1e-9) < 0.03:
                        # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_011] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                        # [BOXPOS_011_MAIN_add_expert_technical_overlays] 메인: 지지·저항/핵심 레벨 라벨 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                        fig.add_annotation(x=sub.index[-1], y=lvl, xref="x", yref="y",
                                           text=f"<b>{label}</b><br>{lvl:,.0f}", showarrow=True,
                                           arrowhead=2, ax=-55, ay=-22 if typ == "R" else 22,
                                           font=dict(size=10, color=P["dn"] if typ == "R" else P["up"], family=FONT_MONO),
                                           bgcolor="rgba(5,9,17,0.88)", bordercolor=line, borderwidth=1)
            except Exception:
                pass

        # 4) 거래량 폭발/장대봉 이벤트
        try:
            vr = ind["vol_ratio"].reindex(sub.index).astype(float)
            vol_candidates = vr[vr >= 1.8].tail(5)
            for dt, ratio in vol_candidates.items():
                try:
                    hi = float(sub.loc[dt, "High"])
                    lo = float(sub.loc[dt, "Low"])
                    o = float(sub.loc[dt, "Open"]); c = float(sub.loc[dt, "Close"])
                    color = P["up"] if c >= o else P["dn"]
                    fig.add_vrect(x0=dt - pd.Timedelta(hours=12), x1=dt + pd.Timedelta(hours=12),
                                  fillcolor="rgba(255,209,102,0.055)", line_width=0, row=1, col=1)
                    # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_012] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                    # [BOXPOS_012_MAIN_add_expert_technical_overlays] 메인: 전문가 이벤트/스윙 콜아웃 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                    fig.add_annotation(x=dt, y=hi + atr * 0.55, xref="x", yref="y",
                                       text=f"<b>거래량 {ratio:.1f}배</b><br>{'매수세 유입' if c>=o else '매도압력'}",
                                       showarrow=True, arrowhead=2, ax=20, ay=-38,
                                       font=dict(size=10, color=color, family=FONT_MONO),
                                       bgcolor="rgba(5,9,17,0.90)", bordercolor=color, borderwidth=1)
                except Exception:
                    continue
        except Exception:
            pass

        # 5) 자동 이벤트 콜아웃: 급등 시작점, 수급 반전, 피보 반응 등
        try:
            chart_events = detect_chart_events(df, ind, main_fib=main_fib, touch_map=touch_map)
            for ev in chart_events[:5]:
                dt = ev.get("date")
                if pd.Timestamp(dt) < sub.index[0]:
                    continue
                price = float(ev.get("price", cp))
                label = str(ev.get("label", "이벤트"))
                icon = str(ev.get("icon", "📌"))
                color = str(ev.get("color", P["accent"]))
                fig.add_trace(go.Scatter(
                    x=[dt], y=[price], mode="markers", showlegend=False,
                    marker=dict(symbol="star", size=15, color=color, line=dict(color="#111", width=1.2)),
                    hovertemplate=f"<b>{icon} {esc(label)}</b><br>%{{x}}<br>%{{y:,.0f}}<extra></extra>"), row=1, col=1)
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_013] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_013_MAIN_add_expert_technical_overlays] 메인: 캔들 패턴/이벤트 마커 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(x=dt, y=price, xref="x", yref="y", text=f"<b>{icon} {esc(label)}</b>",
                                   showarrow=True, arrowhead=2, ax=35, ay=-42,
                                   font=dict(size=10, color=color, family=FONT_MONO),
                                   bgcolor="rgba(5,9,17,0.90)", bordercolor=color, borderwidth=1)
        except Exception:
            pass

        # 6) 현재 전문가 판독 박스
        try:
            ma20 = float(ind["ma20"].iloc[-1]); ma60 = float(ind["ma60"].iloc[-1])
            rsi = float(ind["rsi"].iloc[-1]); macd = float(ind["macd"].iloc[-1]); sig = float(ind["signal"].iloc[-1])
            if cp > ma20 > ma60 and macd > sig:
                verdict = "추세 매수 우위"
                vcolor = P["up"]
            elif cp < ma20 < ma60 and macd < sig:
                verdict = "방어/매도 우위"
                vcolor = P["dn"]
            else:
                verdict = "중립·확인 필요"
                vcolor = P["warn"]
            box = f"<b>전문가 판독</b><br>{verdict}<br>RSI {rsi:.1f} · MACD {'상방' if macd>sig else '하방'}"
            # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_014] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_014_MAIN_add_expert_technical_overlays] 메인: 전문가 판독 박스 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(x=0.985, xref="paper", y=0.90, yref="paper", text=box,
                               showarrow=False, xanchor="right", yanchor="top", align="left",
                               font=dict(size=11 if not mobile else 9, color=vcolor, family=FONT_MONO),
                               bgcolor="rgba(5,9,17,0.88)", bordercolor=vcolor, borderwidth=1.2, borderpad=6)
        except Exception:
            pass
    except Exception:
        return fig
    return fig



def add_expert_indicator_overlays(fig, df: pd.DataFrame, ind: Dict, mobile: bool = False):
    """메인차트 하단 보조지표 패널별 전문가형 해석 표식.

    1번 가격차트뿐 아니라 거래량/수급/MACD/RSI 패널 위에도
    의미 있는 이벤트와 현재 상태를 직접 표시합니다.
    """
    try:
        if df is None or df.empty or len(df) < 20:
            return fig
        sub = df.tail(min(len(df), 180)).copy()
        x_mid = sub.index[len(sub) // 2]
        x_last = sub.index[-1]

        # ── ② 거래량 패널: 폭발/건조/현재 상태 ──
        try:
            vol = ind["vol"].reindex(sub.index).astype(float)
            vol20 = ind["vol20"].reindex(sub.index).astype(float)
            vr = ind["vol_ratio"].reindex(sub.index).replace([np.inf, -np.inf], np.nan).astype(float)
            vmax = float(np.nanmax(vol.values)) if len(vol) else 1.0
            spike = vr[vr >= 1.8].tail(4)
            for dt, ratio in spike.items():
                v = float(vol.loc[dt])
                c = float(sub.loc[dt, "Close"]); o = float(sub.loc[dt, "Open"])
                is_up = c >= o
                color = P["up"] if is_up else P["dn"]
                label = "거래량 폭발 · 매수세" if is_up else "거래량 폭발 · 매도압력"
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_015] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_015_MAIN_add_expert_indicator_overlays] 메인 하단 거래량: 거래량 폭발 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(x=dt, y=v, xref="x", yref="y2",
                    text=f"<b>{label}</b><br>{ratio:.1f}배",
                    showarrow=True, arrowhead=2, ax=20, ay=-38,
                    font=dict(size=9, color=color, family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.90)", bordercolor=color, borderwidth=1, borderpad=4)
            dry = vr[(vr <= 0.45) & (vol20 > 0)].tail(2)
            for dt, ratio in dry.items():
                v = float(vol.loc[dt])
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_016] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_016_MAIN_add_expert_indicator_overlays] 메인 하단 거래량: 거래량 건조 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(x=dt, y=max(v, vmax * 0.05), xref="x", yref="y2",
                    text=f"<b>거래량 건조</b><br>{ratio:.2f}배 · 방향 대기",
                    showarrow=True, arrowhead=2, ax=-25, ay=-30,
                    font=dict(size=9, color=P["txt2"], family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.88)", bordercolor=P["border2"], borderwidth=1, borderpad=4)
            cur_ratio = float(vr.iloc[-1]) if len(vr) and np.isfinite(vr.iloc[-1]) else np.nan
            if np.isfinite(cur_ratio):
                if cur_ratio >= 1.5:
                    msg, col = "현재 거래량 강함", P["up"]
                elif cur_ratio <= 0.6:
                    msg, col = "현재 거래량 약함", P["warn"]
                else:
                    msg, col = "현재 거래량 보통", P["accent"]
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_017] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_017_MAIN_add_expert_indicator_overlays] 메인 하단 거래량: 현재 거래량 상태 박스 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(x=x_last, y=vmax * 0.92, xref="x", yref="y2",
                    text=f"<b>{msg}</b><br>20봉 평균 대비 {cur_ratio:.2f}배",
                    showarrow=False, xanchor="right", yanchor="top",
                    font=dict(size=10, color=col, family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.88)", bordercolor=col, borderwidth=1, borderpad=5)
        except Exception:
            pass

        # ── ③ 수급 패널: 외국인·기관 합산 순유입/순유출, 전환점 ──
        try:
            f = ind.get("foreign_net", pd.Series(0.0, index=df.index)).reindex(sub.index).fillna(0).astype(float)
            inst = ind.get("institution_net", pd.Series(0.0, index=df.index)).reindex(sub.index).fillna(0).astype(float)
            smart = f + inst
            has_flow = float(f.abs().sum() + inst.abs().sum()) > 0
            if has_flow:
                flow5 = smart.rolling(5, min_periods=1).sum()
                y_abs = float(np.nanmax(np.abs(smart.values))) if len(smart) else 1.0
                y_abs = max(y_abs, 1.0)
                cross_up = (flow5 > 0) & (flow5.shift(1) <= 0)
                cross_dn = (flow5 < 0) & (flow5.shift(1) >= 0)
                cross_dates = list(flow5[cross_up | cross_dn].index[-5:])
                for dt in cross_dates:
                    val = float(smart.loc[dt])
                    up = bool(cross_up.loc[dt])
                    col = P["up"] if up else P["dn"]
                    txt = "스마트머니 순유입 전환" if up else "스마트머니 순유출 전환"
                    # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_018] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                    # [BOXPOS_018_MAIN_add_expert_indicator_overlays] 메인 수급: 순유입/순유출 전환 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                    fig.add_annotation(x=dt, y=val if abs(val) > 0 else (y_abs * (0.35 if up else -0.35)), xref="x", yref="y3",
                        text=f"<b>{txt}</b>", showarrow=True, arrowhead=2,
                        ax=25, ay=-34 if up else 34,
                        font=dict(size=9, color=col, family=FONT_MONO),
                        bgcolor="rgba(5,9,17,0.90)", bordercolor=col, borderwidth=1, borderpad=4)
                f5 = float(f.tail(5).sum()); i5 = float(inst.tail(5).sum()); s5 = float(smart.tail(5).sum())
                col = P["up"] if s5 > 0 else P["dn"] if s5 < 0 else P["txt2"]
                msg = "순매수 우위" if s5 > 0 else "순매도 우위" if s5 < 0 else "중립"
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_019] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_019_MAIN_add_expert_indicator_overlays] 메인 수급: 현재 수급 상태 박스 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(x=x_last, y=y_abs * 0.92, xref="x", yref="y3",
                    text=f"<b>최근 5봉 수급 {msg}</b><br>외인 {abbreviate_num(f5)} / 기관 {abbreviate_num(i5)}",
                    showarrow=False, xanchor="right", yanchor="top",
                    font=dict(size=10, color=col, family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.88)", bordercolor=col, borderwidth=1, borderpad=5)
            else:
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_020] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_020_MAIN_add_expert_indicator_overlays] 메인 수급: 데이터 없음 안내 박스 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(x=x_mid, y=0, xref="x", yref="y3",
                    text="<b>수급 데이터 없음</b><br>국내 종목/네이버 수급 연동 시 표시",
                    showarrow=False, font=dict(size=11, color=P["txt2"], family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.72)", bordercolor=P["border2"], borderwidth=1, borderpad=6)
        except Exception:
            pass

        # ── ④ MACD 패널: 크로스, 0선 돌파, 히스토그램 가속/둔화 ──
        try:
            macd = ind["macd"].reindex(sub.index).astype(float)
            sig = ind["signal"].reindex(sub.index).astype(float)
            hist = ind["hist"].reindex(sub.index).astype(float)
            y_min = float(np.nanmin([macd.min(), sig.min(), hist.min()]))
            y_max = float(np.nanmax([macd.max(), sig.max(), hist.max()]))
            span = max(y_max - y_min, 1e-9)
            diff = macd - sig
            bull_cross = (diff > 0) & (diff.shift(1) <= 0)
            bear_cross = (diff < 0) & (diff.shift(1) >= 0)
            for dt in list(diff[bull_cross | bear_cross].index[-6:]):
                bull = bool(bull_cross.loc[dt])
                col = P["up"] if bull else P["dn"]
                txt = "MACD 매수전환" if bull else "MACD 매도전환"
                y = float(macd.loc[dt])
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_021] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_021_MAIN_add_expert_indicator_overlays] 메인 MACD: 크로스/모멘텀 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(x=dt, y=y, xref="x", yref="y5",
                    text=f"<b>{txt}</b>", showarrow=True, arrowhead=2,
                    ax=20, ay=-34 if bull else 34,
                    font=dict(size=9, color=col, family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.90)", bordercolor=col, borderwidth=1, borderpad=4)
            zero_up = (macd > 0) & (macd.shift(1) <= 0)
            zero_dn = (macd < 0) & (macd.shift(1) >= 0)
            for dt in list(macd[zero_up | zero_dn].index[-3:]):
                up = bool(zero_up.loc[dt])
                col = P["up"] if up else P["dn"]
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_022] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_022_MAIN_add_expert_indicator_overlays] 메인 MACD: 0선 돌파/이탈 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(x=dt, y=0, xref="x", yref="y5",
                    text="<b>0선 상향돌파</b>" if up else "<b>0선 하향이탈</b>",
                    showarrow=True, arrowhead=2, ax=-25, ay=-28 if up else 28,
                    font=dict(size=9, color=col, family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.88)", bordercolor=col, borderwidth=1, borderpad=4)
            h3 = hist.tail(3)
            if len(h3) >= 3:
                accel = h3.iloc[-1] > h3.iloc[-2] > h3.iloc[-3]
                decel = h3.iloc[-1] < h3.iloc[-2] < h3.iloc[-3]
                if accel or decel:
                    col = P["up"] if accel else P["dn"]
                    msg = "모멘텀 가속" if accel else "모멘텀 둔화"
                else:
                    col = P["accent"]; msg = "모멘텀 혼조"
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_023] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_023_MAIN_add_expert_indicator_overlays] 메인 MACD: 현재 MACD 상태 박스 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(x=x_last, y=y_max - span * 0.08, xref="x", yref="y5",
                    text=f"<b>MACD {msg}</b><br>Hist {float(hist.iloc[-1]):+.2f}",
                    showarrow=False, xanchor="right", yanchor="top",
                    font=dict(size=10, color=col, family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.88)", bordercolor=col, borderwidth=1, borderpad=5)
        except Exception:
            pass

        # ── ⑤ RSI 패널: 과열/과매도 진입·이탈, 다이버전스 판독 ──
        try:
            rsi = ind["rsi"].reindex(sub.index).astype(float)
            over_in = (rsi >= 70) & (rsi.shift(1) < 70)
            over_out = (rsi < 70) & (rsi.shift(1) >= 70)
            under_in = (rsi <= 30) & (rsi.shift(1) > 30)
            under_out = (rsi > 30) & (rsi.shift(1) <= 30)
            signal_dates = list(rsi[over_in | over_out | under_in | under_out].index[-6:])
            for dt in signal_dates:
                val = float(rsi.loc[dt])
                if bool(over_in.loc[dt]):
                    txt, col, ay = "RSI 과열 진입", P["dn"], -30
                elif bool(over_out.loc[dt]):
                    txt, col, ay = "과열 해소", P["warn"], 28
                elif bool(under_in.loc[dt]):
                    txt, col, ay = "RSI 과매도 진입", P["up"], 30
                else:
                    txt, col, ay = "과매도 탈출", P["up"], -30
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_024] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_024_MAIN_add_expert_indicator_overlays] 메인 RSI: 과열/과매도 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(x=dt, y=val, xref="x", yref="y6",
                    text=f"<b>{txt}</b><br>{val:.1f}", showarrow=True, arrowhead=2,
                    ax=22, ay=ay,
                    font=dict(size=9, color=col, family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.90)", bordercolor=col, borderwidth=1, borderpad=4)
            div = detect_rsi_divergence(ind["close"], ind["rsi"], lookback=70)
            div_type = str(div.get("type", "none"))
            if div_type != "none":
                sev = div.get("severity", "info")
                col = P["dn"] if "bearish" in div_type else P["up"] if "bullish" in div_type else P["accent"]
                msg = str(div.get("message", div_type))
                msg = msg[:80] + ("..." if len(msg) > 80 else "")
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_025] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_025_MAIN_add_expert_indicator_overlays] 메인 RSI: 현재 RSI 상태 박스 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(x=x_last, y=92, xref="x", yref="y6",
                    text=f"<b>RSI Divergence</b><br>{esc(msg)}",
                    showarrow=False, xanchor="right", yanchor="top", align="left",
                    font=dict(size=10, color=col, family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.88)", bordercolor=col, borderwidth=1, borderpad=5)
            else:
                latest = float(rsi.iloc[-1])
                if latest >= 70:
                    msg, col = "현재 RSI 과열권", P["dn"]
                elif latest <= 30:
                    msg, col = "현재 RSI 과매도권", P["up"]
                elif latest >= 55:
                    msg, col = "현재 RSI 강세권", P["up"]
                elif latest <= 45:
                    msg, col = "현재 RSI 약세권", P["warn"]
                else:
                    msg, col = "현재 RSI 중립권", P["accent"]
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_026] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_026_MAIN_add_expert_indicator_overlays] 메인 RSI: MFI 상태 박스 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(x=x_last, y=92, xref="x", yref="y6",
                    text=f"<b>{msg}</b><br>RSI {latest:.1f}",
                    showarrow=False, xanchor="right", yanchor="top",
                    font=dict(size=10, color=col, family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.88)", bordercolor=col, borderwidth=1, borderpad=5)
        except Exception:
            pass
    except Exception:
        return fig
    return fig







ELITE_THEORY_LOGIC_ROWS = [
    {"영역": "1. MACD 본질", "핵심 이론": "MACD는 단기 스윙용 추세추종 지표", "앱 로직": "MACD(12,26,9), Signal, Histogram, 0선 돌파/이탈을 구분. 비추세/하락추세에서는 신호 가중치 축소", "매매 적용": "0선 위 돌파+정배열+거래량이면 매수 후보, 0선 하향 이탈은 방어"},
    {"영역": "2. MACD 0선 매수", "핵심 이론": "초보자는 단순 골든크로스보다 0선 돌파를 중시", "앱 로직": "MACD가 0선 상향 돌파하고 가격이 MA20/MA60 위, 거래량이 증가하면 엘리트 점수 가산", "매매 적용": "스윙 진입 후보. 240일선 아래 또는 240일선 하락 중이면 필터링"},
    {"영역": "3. 240일선 필터", "핵심 이론": "1년선 아래 종목은 본전 매물 부담", "앱 로직": "MA240 계산. 가격이 MA240 아래이거나 MA240 우하향이면 MACD 매수 신뢰도 감점", "매매 적용": "MA240 회복 후 최소 20봉 이상 우상향 확인 시 신뢰도 상승"},
    {"영역": "4. DMI/ADX", "핵심 이론": "ADX가 -DI 위, -DI가 10선 아래로 이탈하면 매도벽 소화", "앱 로직": "ADX>-DI, ADX 상승, -DI 하락, -DI<10, 거래량 증가 조건을 평가", "매매 적용": "매도벽 소화+거래량 장대양봉이면 강한 매수 후보"},
    {"영역": "5. DMI 매도", "핵심 이론": "-DI 상승과 ADX 동반 상승은 하락추세 강화", "앱 로직": "-DI>+DI, -DI 상승, ADX 상승, 가격 MA20 이탈 시 위험 점수 가산", "매매 적용": "보유 물량 축소/손절 후보"},
    {"영역": "6. 볼린저 기본", "핵심 이론": "밴드 이탈은 이상현상이며 방향성 지속/반전 신호", "앱 로직": "BB(20,2), %B, 밴드폭, 스퀴즈 여부, 상단/하단 돌파 여부를 계산", "매매 적용": "비추세 하단매수/상단매도는 보조로만, 추세 돌파를 우선"},
    {"영역": "7. 볼린저 스퀴즈", "핵심 이론": "거래량 건조+밴드 수축 후 상단 돌파가 핵심", "앱 로직": "BB width가 100봉 중앙값의 0.65배 이하, 거래량 건조 후 상단 돌파+거래량 증가 탐지", "매매 적용": "스퀴즈 상방 폭발은 긴급 매수 후보"},
    {"영역": "8. 반대선 이탈 후 즉시 돌파", "핵심 이론": "하단 이탈 후 즉시 상단 돌파는 강한 반전", "앱 로직": "최근 10봉 내 하단 이탈 후 현재 상단 돌파를 탐지. 반대 패턴은 매도 위험", "매매 적용": "상방은 강력 매수, 상단 이탈 후 하단 붕괴는 긴급 매도"},
    {"영역": "9. RSI 50선", "핵심 이론": "RSI 50선은 중단기 추세 기준", "앱 로직": "RSI 50 상향 돌파, 50선 지지, 30선 회복, 70선 이탈을 구분", "매매 적용": "RSI 50 아래에서는 매수 제한, 50 돌파+MACD 동조 시 매수"},
    {"영역": "10. RSI+MACD 치트키", "핵심 이론": "RSI 돌파 시 MACD 골든크로스가 동반되어야 진짜 신호", "앱 로직": "RSI 50/30 돌파와 MACD Signal/0선 돌파 동시성 체크", "매매 적용": "바닥권 RSI 회복+MACD 골든크로스는 매수, 70 이탈+MACD 데드크로스는 매도"},
    {"영역": "11. RSI 다이버전스", "핵심 이론": "가격과 RSI 불일치는 전환 경고", "앱 로직": "Regular/Hidden bullish·bearish divergence 자동 탐지", "매매 적용": "상승 다이버전스는 반등 후보, 하락 다이버전스는 익절/축소"},
    {"영역": "12. 캔들/거래량", "핵심 이론": "캔들과 거래량은 선행지표", "앱 로직": "장대양봉+거래량, 해머/도지/장악형, 윗꼬리 장대음봉+거래량을 탐지", "매매 적용": "바닥권 장대양봉/해머는 매수 후보, 고점권 장대음봉/윗꼬리는 매도"},
    {"영역": "13. 이평 수렴·발산", "핵심 이론": "EMA 5/20/40 수렴 후 거래량 동반 발산", "앱 로직": "EMA5/20/40 밀집도와 정배열 전환, 거래량 증가를 평가", "매매 적용": "퍼펙트오더 초입은 강한 스윙 매수 후보"},
    {"영역": "14. 기준봉 중심값", "핵심 이론": "거래대금 장대양봉 중심값은 핵심 지지", "앱 로직": "최근 기준봉의 중심값을 계산하고 이탈 여부를 손절 기준에 반영", "매매 적용": "기준봉 중심값 지지 시 눌림매수, 이탈 시 손절"},
    {"영역": "15. 컵앤핸들/깃발형", "핵심 이론": "전고점 돌파는 거래대금이 터져야 찐돌파", "앱 로직": "컵앤핸들, 상승깃발, 고점 밀집 후 거래량 돌파를 패턴 엔진에서 탐지", "매매 적용": "돌파 전 선취보다 돌파+거래량 확인"},
    {"영역": "16. 일목 전환선", "핵심 이론": "전환선은 단기 눌림 지지/저항", "앱 로직": "전환선(9일 최고+최저)/2 돌파·지지·이탈 탐지", "매매 적용": "전환선 위 지지+거래량 양봉은 단기 매수 후보"},
    {"영역": "17. 일목 기준선/선행스팬", "핵심 이론": "기준선·단기 선행스팬은 지지/청산 기준", "앱 로직": "기준선(26), 전환선, 선행스팬1/2, 앞구름 양운 여부를 계산", "매매 적용": "전환선/기준선 돌파+양운은 매수, 선행스팬 저점 이탈은 매도"},
    {"영역": "18. CCI+DMI+BI", "핵심 이론": "CCI 100 돌파, -DI 10선 하향, BI 우상향 동시 신호", "앱 로직": "CCI(20), -DI, ADX, Intraday Intensity(BI 대용)를 결합 평가", "매매 적용": "3조건 동시 충족 시 단기 매수 신뢰도 상승"},
    {"영역": "19. 손절/익절", "핵심 이론": "틀리면 빨리 인정하고, 저항/과열에서는 분할", "앱 로직": "ATR, MA20/60, 피보, 기준봉 중심값, 볼밴 하단, MACD 하방을 손절/익절에 반영", "매매 적용": "손절선 이탈 시 즉시 방어, 목표/저항 접근 시 분할익절"},
    {"영역": "20. 종가/단타 필터", "핵심 이론": "거래대금·대장주·재료 지속성이 중요", "앱 로직": "일봉 정배열, 신고가/상단매물 공백, 거래량 급증, 윗꼬리 짧은 장대양봉을 가점", "매매 적용": "장 마감 전 강한 종목만 후보, 후발주/갭 과열은 감점"},
]





# 사용자가 추가 제공한 엘리트강사 기법 보강 항목
ELITE_THEORY_LOGIC_ROWS.extend([
    {"영역": "21. 스토캐스틱 슬로우", "핵심 이론": "5,3,3 설정. 20선 돌파 매수, 80선 이탈 매도", "앱 로직": "%K/%D 골든·데드, 20선 회복, 80선 이탈, MA20/거래량 필터 결합", "매매 적용": "정배열/MA20 위에서 20선 회복+거래량이면 매수 후보, 80선 이탈+약세는 익절/방어"},
    {"영역": "22. OBV+볼륨오실레이터+BI", "핵심 이론": "거래량 3종 조합으로 큰손 수급 확인", "앱 로직": "OBV 고점 돌파, Volume Oscillator(11-20) 양전환, BI 우상향 동시 확인", "매매 적용": "가격 돌파보다 거래량 선행 확인. 3종 동시 개선 시 매수 신뢰도 상승"},
    {"영역": "23. 60일선+MACD", "핵심 이론": "60일선 지지/돌파와 MACD 0선 돌파 조합", "앱 로직": "가격이 60일선 위, 60일선 우상향, MACD 0선/Signal 동조 여부 평가", "매매 적용": "60일선 지지+MACD 0선 돌파는 스윙 매수, 60일선 이탈은 방어"},
    {"영역": "24. 하이타이트 플래그", "핵심 이론": "4~8주 100% 급등 후 20~25% 이내 플랫 조정", "앱 로직": "40봉 고가/저가 상승률, 조정폭, 거래량 감소 후 재돌파 탐지", "매매 적용": "실적/시장상황 동반 시 고위험 고수익 후보, 약세장에서는 신중"},
])


def compute_stochastic_slow(df: pd.DataFrame, k_period: int = 5, k_smooth: int = 3, d_period: int = 3):
    high = df["High"].astype(float)
    low = df["Low"].astype(float)
    close = df["Close"].astype(float)
    lowest = low.rolling(k_period, min_periods=1).min()
    highest = high.rolling(k_period, min_periods=1).max()
    fast_k = (close - lowest) / (highest - lowest + 1e-9) * 100
    slow_k = fast_k.rolling(k_smooth, min_periods=1).mean()
    slow_d = slow_k.rolling(d_period, min_periods=1).mean()
    return slow_k, slow_d


def compute_elite_supplementary_rows(df: pd.DataFrame, ind: Dict) -> List[Dict]:
    rows = []
    try:
        close = ind["close"].astype(float)
        vol = df["Volume"].astype(float).fillna(0)
        ma20 = ind["ma20"].astype(float)
        ma60 = ind["ma60"].astype(float)
        macd = ind["macd"].astype(float)
        obv = ind["obv"].astype(float)
        vo = (vol.rolling(11, min_periods=1).mean() - vol.rolling(20, min_periods=1).mean()) / (vol.rolling(20, min_periods=1).mean() + 1e-9) * 100
        raw_bi = ((2*close - df["High"].astype(float) - df["Low"].astype(float)) / ((df["High"].astype(float)-df["Low"].astype(float))+1e-9)) * vol
        bi = raw_bi.rolling(10, min_periods=3).sum()
        sk, sd = compute_stochastic_slow(df)
        def add(name, signal, score, basis, action):
            rows.append({"기법": name, "현재판정": "🟢 매수우위" if score>=70 else "🔴 방어우위" if score<=35 else "🟡 관망/확인", "점수": score, "신호": signal, "판단근거": basis, "대응": action})
        stoch_buy = sk.iloc[-1] > 20 and sk.iloc[-2] <= 20 and sk.iloc[-1] > sd.iloc[-1] and close.iloc[-1] > ma20.iloc[-1]
        stoch_sell = sk.iloc[-1] < 80 and sk.iloc[-2] >= 80 and sk.iloc[-1] < sd.iloc[-1]
        add("스토캐스틱 5,3,3", "20선 회복+K>D" if stoch_buy else "80선 이탈+K<D" if stoch_sell else "중립", 78 if stoch_buy else 28 if stoch_sell else 52, f"%K {sk.iloc[-1]:.1f}, %D {sd.iloc[-1]:.1f}", "단기 매수" if stoch_buy else "익절/방어" if stoch_sell else "추세와 거래량 확인")
        obv_break = obv.iloc[-1] > obv.rolling(60, min_periods=10).max().shift(1).iloc[-1]
        vo_up = vo.iloc[-1] > 0 and vo.iloc[-2] <= 0
        bi_up = bi.iloc[-1] > bi.iloc[-3] if len(bi) >= 3 else False
        add("OBV+VO+BI", "거래량 3종 개선" if (obv_break and vo_up and bi_up) else "혼조", 82 if (obv_break and vo_up and bi_up) else 55 if (vo.iloc[-1]>0 and bi_up) else 42, f"VO {vo.iloc[-1]:.1f}, BI {'상승' if bi_up else '둔화'}", "매수 신뢰도 상승" if (obv_break and vo_up and bi_up) else "거래량 추가 확인")
        ma60_up = ma60.iloc[-1] > ma60.iloc[-20] if len(ma60) >= 20 else False
        macd_zero = macd.iloc[-1] > 0 and macd.iloc[-2] <= 0
        add("60일선+MACD", "60선 위+MACD 0선 돌파" if (close.iloc[-1]>ma60.iloc[-1] and ma60_up and macd_zero) else "60선 이탈" if close.iloc[-1]<ma60.iloc[-1] else "관찰", 84 if (close.iloc[-1]>ma60.iloc[-1] and ma60_up and macd_zero) else 30 if close.iloc[-1]<ma60.iloc[-1] else 55, f"60선 {'상승' if ma60_up else '둔화'}, MACD {macd.iloc[-1]:.1f}", "스윙 매수" if (close.iloc[-1]>ma60.iloc[-1] and ma60_up and macd_zero) else "방어" if close.iloc[-1]<ma60.iloc[-1] else "0선 돌파 대기")
    except Exception as e:
        rows.append({"기법":"보강 기법", "현재판정":"⚠️ 오류", "점수":0, "신호":"계산 오류", "판단근거":str(e)[:80], "대응":"데이터 확인"})
    return rows


def compute_elite_advanced_techniques(df: pd.DataFrame, ind: Dict) -> Dict:
    """사용자가 정리한 MACD/DMI/BB/RSI/일목/CCI/캔들 기법을 점수화."""
    out = {"score_adj": 0.0, "buy": [], "sell": [], "neutral": []}
    try:
        if df is None or len(df) < 60:
            out["neutral"].append("고급 기법 계산용 봉 수 부족")
            return out
        close = ind["close"].astype(float)
        high = df["High"].astype(float); low = df["Low"].astype(float); open_ = df["Open"].astype(float)
        vol = df["Volume"].astype(float).fillna(0)
        price = float(close.iloc[-1])
        macd = ind["macd"].astype(float); sig = ind["signal"].astype(float); hist = ind["hist"].astype(float)
        rsi = ind["rsi"].astype(float); adx = ind["adx"].astype(float); plus_di = ind["plus_di"].astype(float); minus_di = ind["minus_di"].astype(float)
        bb_upper = ind["bb_upper"].astype(float); bb_lower = ind["bb_lower"].astype(float); bb_width = ind["bb_width"].astype(float)
        vr = ind["vol_ratio"].replace([np.inf, -np.inf], np.nan).fillna(0).astype(float)

        # MACD 0선 + 240일선 필터
        ma240 = close.rolling(240, min_periods=60).mean()
        ma240_slope = ma240.diff(20)
        macd_zero_up = macd.iloc[-1] > 0 and macd.iloc[-2] <= 0
        macd_zero_dn = macd.iloc[-1] < 0 and macd.iloc[-2] >= 0
        if macd_zero_up:
            if np.isfinite(ma240.iloc[-1]) and price > ma240.iloc[-1] and ma240_slope.iloc[-1] > 0:
                out["score_adj"] += 8; out["buy"].append("MACD 0선 돌파 + 240일선 위/우상향")
            else:
                out["score_adj"] += 2; out["neutral"].append("MACD 0선 돌파이나 240일선 필터 미충족")
        if macd_zero_dn:
            out["score_adj"] -= 8; out["sell"].append("MACD 0선 하향 이탈")

        # DMI: ADX > -DI, -DI 10선 이탈, ADX 상승
        minus_di_down10 = minus_di.iloc[-1] < 10 and minus_di.iloc[-2] >= 10
        adx_up = adx.iloc[-1] > adx.iloc[-3] if len(adx) >= 3 else False
        if adx.iloc[-1] > minus_di.iloc[-1] and minus_di_down10 and adx_up and vr.iloc[-1] >= 1.2:
            out["score_adj"] += 9; out["buy"].append("DMI 매도벽 소화(-DI 10선 이탈)+ADX 상승+거래량")
        if minus_di.iloc[-1] > plus_di.iloc[-1] and adx_up and price < ind["ma20"].iloc[-1]:
            out["score_adj"] -= 7; out["sell"].append("DMI 매도세 우위 + ADX 상승")

        # Bollinger squeeze / 반대선 이탈 후 즉시 돌파
        bbw_med = float(bb_width.rolling(100, min_periods=20).median().iloc[-1])
        squeeze = float(bb_width.iloc[-2]) < bbw_med * 0.65 if np.isfinite(bbw_med) else False
        upper_break = close.iloc[-1] > bb_upper.iloc[-1] and close.iloc[-2] <= bb_upper.iloc[-2]
        lower_break = close.iloc[-1] < bb_lower.iloc[-1] and close.iloc[-2] >= bb_lower.iloc[-2]
        recent_lower_pierce = bool((close.tail(10) < bb_lower.tail(10)).any())
        recent_upper_pierce = bool((close.tail(10) > bb_upper.tail(10)).any())
        if squeeze and upper_break and vr.iloc[-1] >= 1.2:
            out["score_adj"] += 8; out["buy"].append("볼린저 스퀴즈 후 상단 돌파")
        if recent_lower_pierce and upper_break and vr.iloc[-1] >= 1.2:
            out["score_adj"] += 10; out["buy"].append("하단 이탈 후 즉시 상단 돌파 패턴")
        if recent_upper_pierce and lower_break:
            out["score_adj"] -= 10; out["sell"].append("상단 이탈 후 하단 붕괴 패턴")

        # RSI+MACD: 50선 돌파 + MACD 동조 / 70 이탈 + 데드크로스
        rsi50_up = rsi.iloc[-1] > 50 and rsi.iloc[-2] <= 50
        rsi70_down = rsi.iloc[-1] < 70 and rsi.iloc[-2] >= 70
        macd_gold = macd.iloc[-1] > sig.iloc[-1] and macd.iloc[-2] <= sig.iloc[-2]
        macd_dead = macd.iloc[-1] < sig.iloc[-1] and macd.iloc[-2] >= sig.iloc[-2]
        if rsi50_up and (macd_gold or macd.iloc[-1] > 0):
            out["score_adj"] += 7; out["buy"].append("RSI 50선 돌파 + MACD 동조")
        if rsi70_down and macd_dead:
            out["score_adj"] -= 8; out["sell"].append("RSI 과열 이탈 + MACD 데드크로스")

        # CCI(20) + DMI + BI 대용
        tp = (high + low + close) / 3
        sma_tp = tp.rolling(20, min_periods=10).mean()
        mad = (tp - sma_tp).abs().rolling(20, min_periods=10).mean()
        cci = (tp - sma_tp) / (0.015 * (mad + 1e-9))
        cci100_up = cci.iloc[-1] > 100 and cci.iloc[-2] <= 100
        cci_m100_up = cci.iloc[-1] > -100 and cci.iloc[-2] <= -100
        bi = (((close - low) - (high - close)) / ((high - low) + 1e-9) * vol).rolling(10, min_periods=3).sum()
        if (cci100_up or cci_m100_up) and minus_di.iloc[-1] < 10 and bi.iloc[-1] > bi.iloc[-3] and vr.iloc[-1] >= 1.1:
            out["score_adj"] += 8; out["buy"].append("CCI 돌파 + -DI 10 이하 + BI 우상향")

        # 일목 전환선/기준선/선행스팬
        conv = (high.rolling(9, min_periods=5).max() + low.rolling(9, min_periods=5).min()) / 2
        base = (high.rolling(26, min_periods=10).max() + low.rolling(26, min_periods=10).min()) / 2
        span1_now = (conv + base) / 2
        span2_now = (high.rolling(52, min_periods=20).max() + low.rolling(52, min_periods=20).min()) / 2
        conv_up = price > conv.iloc[-1] and close.iloc[-2] <= conv.iloc[-2]
        base_up = price > base.iloc[-1] and close.iloc[-2] <= base.iloc[-2]
        cloud_bull = span1_now.iloc[-1] > span2_now.iloc[-1]
        if conv_up and cloud_bull and vr.iloc[-1] >= 1.1:
            out["score_adj"] += 6; out["buy"].append("일목 전환선 돌파 + 앞구름 양운")
        if price < base.iloc[-1] and close.iloc[-2] >= base.iloc[-2]:
            out["score_adj"] -= 6; out["sell"].append("일목 기준선 하향 이탈")

        # 캔들: 장대양봉/해머/윗꼬리 장대음봉
        body = close.iloc[-1] - open_.iloc[-1]
        rng = max(high.iloc[-1] - low.iloc[-1], 1e-9)
        lower_tail = min(open_.iloc[-1], close.iloc[-1]) - low.iloc[-1]
        upper_tail = high.iloc[-1] - max(open_.iloc[-1], close.iloc[-1])
        if body > 0 and body / rng >= 0.55 and vr.iloc[-1] >= 1.5:
            out["score_adj"] += 6; out["buy"].append("거래량 동반 장대양봉")
        if lower_tail / rng >= 0.55 and close.iloc[-1] > open_.iloc[-1] and price <= ind["ma20"].iloc[-1] * 1.03:
            out["score_adj"] += 4; out["buy"].append("해머형 아래꼬리 반전 후보")
        if upper_tail / rng >= 0.50 and vr.iloc[-1] >= 1.4 and close.iloc[-1] < open_.iloc[-1]:
            out["score_adj"] -= 6; out["sell"].append("윗꼬리 장대음봉+거래량 분배 경고")

        # EMA 5/20/40 수렴 후 발산
        ema5 = close.ewm(span=5, adjust=False).mean(); ema20 = close.ewm(span=20, adjust=False).mean(); ema40 = close.ewm(span=40, adjust=False).mean()
        spread_prev = (pd.concat([ema5, ema20, ema40], axis=1).max(axis=1) - pd.concat([ema5, ema20, ema40], axis=1).min(axis=1)) / close
        if spread_prev.iloc[-4] < 0.035 and ema5.iloc[-1] > ema20.iloc[-1] > ema40.iloc[-1] and vr.iloc[-1] >= 1.25:
            out["score_adj"] += 7; out["buy"].append("EMA5/20/40 수렴 후 정배열 발산")

        # ── 일목균형표 후행스팬 데드크로스 (초강력 매도 신호) 연산 ──
        try:
            span2 = (high.rolling(52).max() + low.rolling(52).min()) / 2
            span2_past_bar = span2.iloc[-52] if len(span2) >= 52 else np.nan
            span2_prev_past_bar = span2.iloc[-53] if len(span2) >= 53 else np.nan
            
            chikou_span2_cross = close.iloc[-1] < span2_past_bar and close.iloc[-2] >= span2_prev_past_bar if np.isfinite(span2_past_bar) else False
            chikou_past_price_cross = close.iloc[-1] < close.iloc[-26] and close.iloc[-2] >= close.iloc[-27] if len(close) >= 27 else False
            
            if chic_span2_check := (close.iloc[-1] < span2_past_bar):
                # 약세 유지 중
                pass
            if chikou_span2_cross:
                out["score_adj"] -= 14
                out["sell"].append("일목 후행스팬이 26일 전 장기스팬2 하향이탈 (★초강력 매도 경보!)")
            elif chikou_past_price_cross:
                out["score_adj"] -= 9
                out["sell"].append("일목 후행스팬이 26일 전 주가 하향이탈 (★매도 경보!)")
        except Exception:
            pass

        out["score_adj"] = float(np.clip(out["score_adj"], -25, 25))
    except Exception as e:
        out["neutral"].append(f"고급기법 계산 오류: {str(e)[:60]}")
    return out



def compute_elite_technique_breakdown(df: pd.DataFrame, ind: Dict, main_fib: Optional[Dict], trade_plan: Dict, flow_has_data: bool, flow_bias: str) -> List[Dict]:
    """엘리트 기법별 현재 차트 판정표."""
    rows: List[Dict] = []
    try:
        close = ind["close"].astype(float)
        high = df["High"].astype(float); low = df["Low"].astype(float); open_ = df["Open"].astype(float)
        vol = df["Volume"].astype(float).fillna(0)
        price = float(close.iloc[-1])
        ma20 = float(ind["ma20"].iloc[-1]); ma60 = float(ind["ma60"].iloc[-1]); ma120 = float(ind["ma120"].iloc[-1])
        macd = ind["macd"].astype(float); sig = ind["signal"].astype(float)
        rsi = ind["rsi"].astype(float)
        adx = ind["adx"].astype(float); plus_di = ind["plus_di"].astype(float); minus_di = ind["minus_di"].astype(float)
        bb_upper = ind["bb_upper"].astype(float); bb_lower = ind["bb_lower"].astype(float); bb_width = ind["bb_width"].astype(float)
        vr = ind["vol_ratio"].replace([np.inf, -np.inf], np.nan).fillna(0).astype(float)
        def add(name, signal, score, basis, action, color):
            grade = "🟢 매수우위" if score >= 70 else "🔴 방어우위" if score <= 35 else "🟡 관망/확인"
            rows.append({"기법": name, "현재판정": grade, "점수": int(round(score)), "신호": signal, "판단근거": basis, "대응": action, "색상": color})
        ma240 = close.rolling(240, min_periods=60).mean(); ma240_slope = ma240.diff(20)
        macd_zero_up = macd.iloc[-1] > 0 and macd.iloc[-2] <= 0; macd_zero_dn = macd.iloc[-1] < 0 and macd.iloc[-2] >= 0
        if macd_zero_up and np.isfinite(ma240.iloc[-1]) and price > ma240.iloc[-1] and ma240_slope.iloc[-1] > 0:
            add("MACD 0선", "0선 돌파+240선 통과", 86, f"MACD {macd.iloc[-1]:.2f}", "스윙 매수 후보", "green")
        elif macd_zero_dn:
            add("MACD 0선", "0선 하향이탈", 22, f"MACD {macd.iloc[-1]:.2f}", "비중축소/손절 점검", "red")
        else:
            add("MACD 0선", "대기", 52 if macd.iloc[-1] > 0 else 42, f"MACD {'양수' if macd.iloc[-1]>0 else '음수'}", "0선 돌파/이탈 확인", "yellow")
        minus_di_down10 = minus_di.iloc[-1] < 10 and minus_di.iloc[-2] >= 10
        adx_up = adx.iloc[-1] > adx.iloc[-3] if len(adx) >= 3 else False
        if adx.iloc[-1] > minus_di.iloc[-1] and minus_di_down10 and adx_up and vr.iloc[-1] >= 1.2:
            add("DMI/ADX", "-DI 10선 이탈+ADX 상승", 88, f"ADX {adx.iloc[-1]:.1f}, -DI {minus_di.iloc[-1]:.1f}", "강한 매수 후보", "green")
        elif minus_di.iloc[-1] > plus_di.iloc[-1] and adx_up and price < ma20:
            add("DMI/ADX", "매도세 우위+ADX 상승", 24, f"-DI {minus_di.iloc[-1]:.1f} > +DI {plus_di.iloc[-1]:.1f}", "단기 방어", "red")
        else:
            add("DMI/ADX", "중립", 55 if adx.iloc[-1] > 20 else 45, f"ADX {adx.iloc[-1]:.1f}", "추세강도 확인", "yellow")
        bbw_med = float(bb_width.rolling(100, min_periods=20).median().iloc[-1]); squeeze = float(bb_width.iloc[-2]) < bbw_med * 0.65 if np.isfinite(bbw_med) else False
        upper_break = close.iloc[-1] > bb_upper.iloc[-1] and close.iloc[-2] <= bb_upper.iloc[-2]
        lower_break = close.iloc[-1] < bb_lower.iloc[-1] and close.iloc[-2] >= bb_lower.iloc[-2]
        recent_lower_pierce = bool((close.tail(10) < bb_lower.tail(10)).any()); recent_upper_pierce = bool((close.tail(10) > bb_upper.tail(10)).any())
        if squeeze and upper_break and vr.iloc[-1] >= 1.2:
            add("볼린저 스퀴즈", "수축 후 상단 돌파", 86, f"BB폭 {bb_width.iloc[-1]:.3f}", "단기 슈팅 후보", "green")
        elif recent_lower_pierce and upper_break:
            add("볼린저 반대선", "하단 이탈 후 상단 돌파", 90, "반전 치트키", "강한 매수 후보", "green")
        elif recent_upper_pierce and lower_break:
            add("볼린저 반대선", "상단 이탈 후 하단 붕괴", 18, "강한 매도 패턴", "손절/축소", "red")
        else:
            add("볼린저밴드", "대기", 52, f"%B {float(ind['pct_b'].iloc[-1]):.2f}", "상단/하단 돌파 확인", "yellow")
        rsi50_up = rsi.iloc[-1] > 50 and rsi.iloc[-2] <= 50; rsi70_down = rsi.iloc[-1] < 70 and rsi.iloc[-2] >= 70
        macd_gold = macd.iloc[-1] > sig.iloc[-1] and macd.iloc[-2] <= sig.iloc[-2]; macd_dead = macd.iloc[-1] < sig.iloc[-1] and macd.iloc[-2] >= sig.iloc[-2]
        if rsi50_up and (macd_gold or macd.iloc[-1] > 0):
            add("RSI+MACD", "RSI 50 돌파+MACD 동조", 84, f"RSI {rsi.iloc[-1]:.1f}", "매수 후보", "green")
        elif rsi70_down and macd_dead:
            add("RSI+MACD", "RSI 70 이탈+MACD 데드", 20, f"RSI {rsi.iloc[-1]:.1f}", "익절/축소", "red")
        else:
            add("RSI+MACD", "중립", 58 if rsi.iloc[-1] > 50 and macd.iloc[-1] > sig.iloc[-1] else 45, f"RSI {rsi.iloc[-1]:.1f}", "동조 신호 대기", "yellow")
        ema5 = close.ewm(span=5, adjust=False).mean(); ema20 = close.ewm(span=20, adjust=False).mean(); ema40 = close.ewm(span=40, adjust=False).mean()
        spread_prev = (pd.concat([ema5, ema20, ema40], axis=1).max(axis=1) - pd.concat([ema5, ema20, ema40], axis=1).min(axis=1)) / close
        if spread_prev.iloc[-4] < 0.035 and ema5.iloc[-1] > ema20.iloc[-1] > ema40.iloc[-1] and vr.iloc[-1] >= 1.25:
            add("EMA 수렴·발산", "수렴 후 정배열 발산", 86, f"거래량 {vr.iloc[-1]:.2f}배", "퍼펙트오더 매수 후보", "green")
        else:
            add("EMA 수렴·발산", "대기", 60 if ema5.iloc[-1]>ema20.iloc[-1]>ema40.iloc[-1] else 44, "EMA 배열 확인", "발산 초입 확인", "yellow")
        conv = (high.rolling(9, min_periods=5).max() + low.rolling(9, min_periods=5).min()) / 2
        base = (high.rolling(26, min_periods=10).max() + low.rolling(26, min_periods=10).min()) / 2
        span1_now = (conv + base) / 2; span2_now = (high.rolling(52, min_periods=20).max() + low.rolling(52, min_periods=20).min()) / 2
        conv_up = price > conv.iloc[-1] and close.iloc[-2] <= conv.iloc[-2]; base_down = price < base.iloc[-1] and close.iloc[-2] >= base.iloc[-2]; cloud_bull = span1_now.iloc[-1] > span2_now.iloc[-1]
        
        # 일목 전환선 고도화 판정 (최고가 조건 & 매매금지 조건)
        is_9_high = (high.iloc[-1] == high.rolling(9).max().iloc[-1])
        if price < conv.iloc[-1]:
            add("일목 전환선", "매매 금지 (전환선 아래)", 20, f"현재가 {price:,.0f} < 전환선 {conv.iloc[-1]:,.0f}", "절대 매매 금지", "red")
        elif is_9_high and conv_up:
            add("일목 전환선", "최고가 돌파 눌림목 성공", 90, f"9봉 최고가 경신 + 전환선 돌파", "강력 단타/스윙 진입", "green")
        elif conv_up and cloud_bull and vr.iloc[-1] >= 1.1:
            add("일목 전환선/구름", "전환선 돌파+양운", 82, f"전환선 {conv.iloc[-1]:,.0f}", "단기 매수 후보", "green")
        elif base_down:
            add("일목 기준선", "기준선 하향 이탈", 25, f"기준선 {base.iloc[-1]:,.0f}", "방어", "red")
        else:
            add("일목균형", "중립", 56 if price > conv.iloc[-1] and cloud_bull else 44, "전환선/구름 확인", "기준선·구름 돌파 확인", "yellow")

        # 일목균형표 후행스팬 데드크로스 (초강력 매도 신호) 분석표 추가
        try:
            span2 = (high.rolling(52).max() + low.rolling(52).min()) / 2
            span2_past_bar = span2.iloc[-52] if len(span2) >= 52 else np.nan
            span2_prev_past_bar = span2.iloc[-53] if len(span2) >= 53 else np.nan
            
            chikou_span2_cross = close.iloc[-1] < span2_past_bar and close.iloc[-2] >= span2_prev_past_bar if np.isfinite(span2_past_bar) else False
            chikou_past_price_cross = close.iloc[-1] < close.iloc[-26] and close.iloc[-2] >= close.iloc[-27] if len(close) >= 27 else False
            
            if chikou_span2_cross:
                add("일목 후행스팬 역전", "★초강력 매도 경보", 15, "후행스팬(오늘 종가)이 26일 전의 선행스팬2 하향이탈 완료", "전량 매도/비중 강력 축소", "red")
            elif chikou_past_price_cross:
                add("일목 후행스팬 역전", "★매도 신호", 30, "후행스팬(오늘 종가)이 26일 전의 주가 하향이탈 완료", "분할 매도/비중 축소", "red")
            elif close.iloc[-1] < close.iloc[-26]:
                add("일목 후행스팬", "약세 유지 (매수 금지)", 38, "후행스팬이 26일 전 주가 아래에 무겁게 깔려있음", "신규 진입 절대 금지/매수 대기", "red")
            else:
                add("일목 후행스팬", "강세 지속", 82, "후행스팬이 26일 전 주가 위에 위치", "추세 추종 보유", "green")
        except Exception:
            pass

        # 스토캐스틱 슬로우 (5,3,3) + 거래량 50일 이평선 돌파 기법
        try:
            vol50 = ind["vol50"] if "vol50" in ind else vol.rolling(50, min_periods=10).mean()
            low5 = low.rolling(5).min()
            high5 = high.rolling(5).max()
            k_raw = (close - low5) / (high5 - low5 + 1e-9) * 100
            stoch_k = k_raw.rolling(3).mean()
            stoch_d = stoch_k.rolling(3).mean()
            st_gold = stoch_k.iloc[-1] > stoch_d.iloc[-1] and stoch_k.iloc[-2] <= stoch_d.iloc[-2] if len(stoch_k) >= 2 else False
            st_oversold = stoch_k.iloc[-1] < 25 or stoch_k.iloc[-2] < 25
            v_spike_50 = vol.iloc[-1] > vol50.iloc[-1] * 1.5 if len(vol50) > 0 else False
            if st_gold and st_oversold and v_spike_50:
                add("스토캐스틱+거래량50선", "침체구조 돌파+거래대급증", 92, f"K: {stoch_k.iloc[-1]:.1f}, Vol Ratio: {vol.iloc[-1]/(vol50.iloc[-1]+1e-9):.1f}배", "상승 확률 매우 높음 (스윙 진입)", "green")
            elif st_gold and st_oversold:
                add("스토캐스틱+거래량50선", "침체 골든크로스", 65, f"K: {stoch_k.iloc[-1]:.1f}", "모멘텀 회복 관찰", "yellow")
            else:
                add("스토캐스틱+거래량50선", "대기/중립", 50, f"K: {stoch_k.iloc[-1]:.1f}", "침체 이탈 골든크로스 대기", "yellow")
        except Exception:
            pass
        tp = (high + low + close) / 3; sma_tp = tp.rolling(20, min_periods=10).mean(); mad = (tp - sma_tp).abs().rolling(20, min_periods=10).mean(); cci = (tp - sma_tp) / (0.015 * (mad + 1e-9))
        cci_up = (cci.iloc[-1] > 100 and cci.iloc[-2] <= 100) or (cci.iloc[-1] > -100 and cci.iloc[-2] <= -100)
        bi = (((close - low) - (high - close)) / ((high - low) + 1e-9) * vol).rolling(10, min_periods=3).sum()
        if cci_up and minus_di.iloc[-1] < 10 and bi.iloc[-1] > bi.iloc[-3] and vr.iloc[-1] >= 1.1:
            add("CCI+DMI+BI", "3중 매수 조합", 88, f"CCI {cci.iloc[-1]:.1f}", "단기 매수 신뢰도 높음", "green")
        else:
            add("CCI+DMI+BI", "대기", 50, f"CCI {cci.iloc[-1]:.1f}", "3조건 동시 충족 대기", "yellow")
        body = close.iloc[-1] - open_.iloc[-1]; rng = max(high.iloc[-1] - low.iloc[-1], 1e-9)
        lower_tail = min(open_.iloc[-1], close.iloc[-1]) - low.iloc[-1]; upper_tail = high.iloc[-1] - max(open_.iloc[-1], close.iloc[-1])
        if body > 0 and body / rng >= 0.55 and vr.iloc[-1] >= 1.5:
            add("캔들+거래량", "거래량 장대양봉", 82, f"거래량 {vr.iloc[-1]:.2f}배", "매수세 유입", "green")
        elif upper_tail / rng >= 0.50 and vr.iloc[-1] >= 1.4 and close.iloc[-1] < open_.iloc[-1]:
            add("캔들+거래량", "윗꼬리 장대음봉", 22, f"거래량 {vr.iloc[-1]:.2f}배", "분배/매도 경고", "red")
        elif lower_tail / rng >= 0.55 and close.iloc[-1] > open_.iloc[-1]:
            add("캔들+거래량", "해머형 반전 후보", 68, "아래꼬리 매수세", "지지 확인", "yellow")
        else:
            add("캔들+거래량", "특이 신호 없음", 50, "일반 캔들", "다음 봉 확인", "yellow")
        if flow_has_data:
            add("수급/주도성", "순유입" if "순유입" in flow_bias else "순유출" if "순유출" in flow_bias else "중립", 72 if "순유입" in flow_bias else 32 if "순유출" in flow_bias else 50, flow_bias, "수급 확인", "green" if "순유입" in flow_bias else "red" if "순유출" in flow_bias else "yellow")
        else:
            add("수급/주도성", "데이터 없음", 50, "수급 미확인", "가격/거래량 중심 판단", "yellow")
    except Exception as e:
        rows.append({"기법": "엘리트 기법 판정", "현재판정": "⚠️ 오류", "점수": 0, "신호": "계산 오류", "판단근거": str(e)[:120], "대응": "데이터 확인", "색상": "red"})
    return rows

def compute_elite_priority_model(df: pd.DataFrame, ind: Dict, main_fib: Dict, trade_plan: Dict, flow_has_data: bool, flow_bias: str, strictness: int = 2) -> Dict:
    """엘리트강사식 우선 적용 모델.

    특정 유튜브 채널의 모든 영상을 그대로 복제한 것이 아니라, 사용자가 지정한 방향에 맞춰
    '추세-거래량-눌림/돌파-지지/저항-손절' 중심의 기술적 매매 원칙을 앱 로직으로 구조화한 모델입니다.
    strictness: 1=완화, 2=표준, 3=엄격
    """
    try:
        close = ind["close"].astype(float)
        price = float(close.iloc[-1])
        ma20 = float(ind["ma20"].iloc[-1]); ma60 = float(ind["ma60"].iloc[-1]); ma120 = float(ind["ma120"].iloc[-1])
        rsi = float(ind["rsi"].iloc[-1]); macd = float(ind["macd"].iloc[-1]); sig = float(ind["signal"].iloc[-1])
        vr = float(ind["vol_ratio"].iloc[-1])
        atr = float(ind["atr"].iloc[-1])
        ret5 = float(close.pct_change(5).fillna(0).iloc[-1])
        high20_prev = float(close.rolling(20, min_periods=5).max().shift(1).iloc[-1])
        low20_prev = float(close.rolling(20, min_periods=5).min().shift(1).iloc[-1])
        current_ratio = (price - main_fib["low"]) / (main_fib["range"] + 1e-9) if main_fib else np.nan
        score = 50.0
        buy_points: List[str] = []
        sell_points: List[str] = []
        neutral_points: List[str] = []

        # 추세 구조
        if price > ma20 > ma60:
            score += 12; buy_points.append("현재가>MA20>MA60 단기 상승 정배열")
        elif price < ma20 < ma60:
            score -= 14; sell_points.append("현재가<MA20<MA60 하락 배열")
        if ma60 > ma120:
            score += 7; buy_points.append("MA60>MA120 중기 추세 우위")
        elif ma60 < ma120 and price < ma120:
            score -= 7; sell_points.append("장기선 아래 약세 구간")

        # 돌파/눌림
        if np.isfinite(high20_prev) and price > high20_prev and vr >= 1.25:
            score += 12; buy_points.append("20봉 고점 돌파 + 거래량 동반")
        if price > ma20 and close.iloc[-2] <= ind["ma20"].iloc[-2] and vr >= 1.05:
            score += 8; buy_points.append("MA20 재돌파 눌림 회복")
        if np.isfinite(low20_prev) and price < low20_prev and vr >= 1.2:
            score -= 13; sell_points.append("20봉 저점 이탈 + 거래량 증가")
        if price < ma20 and close.iloc[-2] >= ind["ma20"].iloc[-2]:
            score -= 8; sell_points.append("MA20 하향 이탈")

        # 거래량
        if vr >= 2.0 and close.iloc[-1] > close.iloc[-2]:
            score += 9; buy_points.append(f"거래량 {vr:.1f}배 상승봉")
        elif vr >= 1.6 and close.iloc[-1] < close.iloc[-2]:
            score -= 9; sell_points.append(f"거래량 {vr:.1f}배 하락봉")
        elif vr < 0.55:
            neutral_points.append("거래량 건조: 방향 확인 대기")

        # 모멘텀
        if macd > sig and 45 <= rsi <= 68:
            score += 8; buy_points.append("MACD 상방 + RSI 매수 적정권")
        elif macd < sig and rsi < 45:
            score -= 8; sell_points.append("MACD 하방 + RSI 약세권")
        if rsi >= 75:
            score -= 5; sell_points.append("RSI 과열권: 추격매수 금지/분할익절 후보")
        if rsi <= 30 and price > ma20:
            score += 4; buy_points.append("과매도 후 MA20 회복")

        # 피보 위치
        if np.isfinite(current_ratio):
            if 0.50 <= current_ratio <= 0.786 and price >= trade_plan.get("support1", price) * 0.995:
                score += 7; buy_points.append("피보 0.5~0.786 핵심 회복/지지권")
            elif current_ratio < 0.382:
                score -= 6; sell_points.append("피보 0.382 하회: 구조 약화")

        # 수급
        if flow_has_data:
            if "순유입" in flow_bias:
                score += 5; buy_points.append("외국인·기관 합산 순유입")
            elif "순유출" in flow_bias:
                score -= 5; sell_points.append("외국인·기관 합산 순유출")
        else:
            neutral_points.append("수급 데이터 미확인")

        # 손익비/방어선
        rr1 = float(trade_plan.get("rr1", 0))
        if rr1 >= 1.5:
            score += 5; buy_points.append(f"1차 목표 손익비 {rr1:.2f}배")
        elif rr1 < 0.8:
            score -= 4; sell_points.append("손익비 부족")

        # 사용자가 제공한 엘리트 세부기법(MACD 0선, DMI, 볼밴 스퀴즈, RSI+MACD, 일목, CCI, 캔들, EMA 수렴발산) 반영
        advanced = compute_elite_advanced_techniques(df, ind)
        score += float(advanced.get("score_adj", 0.0))
        buy_points.extend(advanced.get("buy", [])[:5])
        sell_points.extend(advanced.get("sell", [])[:5])
        neutral_points.extend(advanced.get("neutral", [])[:3])

        # 엄격도 보정
        if strictness >= 3:
            score -= 4
            if vr < 1.2: score -= 4; neutral_points.append("엄격모드: 거래량 확인 부족")
            if not (price > ma20 > ma60): score -= 5; neutral_points.append("엄격모드: 정배열 미충족")
        elif strictness <= 1:
            score += 2

        score = float(np.clip(score, 0, 100))
        strong_buy = score >= (76 if strictness < 3 else 82) and len(buy_points) >= (3 if strictness < 3 else 4) and len(sell_points) <= 1
        strong_sell = score <= (38 if strictness < 3 else 42) and len(sell_points) >= 2
        if strong_buy:
            grade = "엘리트 매수우위"
            action = "눌림/돌파 매수 우선"
            status = "good"
        elif strong_sell:
            grade = "엘리트 방어우위"
            action = "손절·비중축소 우선"
            status = "bad"
        elif score >= 60:
            grade = "엘리트 관찰매수"
            action = "확인 후 분할 접근"
            status = "warn"
        elif score <= 48:
            grade = "엘리트 관망/방어"
            action = "신규매수 보류"
            status = "warn"
        else:
            grade = "엘리트 중립"
            action = "방향 확인 대기"
            status = "info"
        return {"score": score, "grade": grade, "action": action, "status": status, "strong_buy": strong_buy, "strong_sell": strong_sell, "buy_points": buy_points[:6], "sell_points": sell_points[:6], "neutral_points": neutral_points[:4]}
    except Exception as e:
        return {"score": 50.0, "grade": "엘리트 평가불가", "action": "데이터 확인 필요", "status": "info", "strong_buy": False, "strong_sell": False, "buy_points": [], "sell_points": [str(e)[:80]], "neutral_points": []}
def add_elite_confluence_action_signals(fig, df: pd.DataFrame, ind: Dict, mobile: bool = False):
    """엘리트형 강력 매수/긴급 매도 시그널만 상시 표시.

    단일 지표 이벤트가 아니라 추세·거래량·모멘텀·RSI가 동시에 맞을 때만 표시합니다.
    나머지 일반 기술 이벤트는 hover 표식으로 전환됩니다.
    """
    try:
        if df is None or df.empty or len(df) < 60:
            return fig
        sub = df.tail(min(len(df), 70)).copy()
        close = ind["close"].reindex(sub.index).astype(float)
        ma20 = ind["ma20"].reindex(sub.index).astype(float)
        ma60 = ind["ma60"].reindex(sub.index).astype(float)
        rsi = ind["rsi"].reindex(sub.index).astype(float)
        macd = ind["macd"].reindex(sub.index).astype(float)
        sig = ind["signal"].reindex(sub.index).astype(float)
        vr = ind["vol_ratio"].reindex(sub.index).replace([np.inf, -np.inf], np.nan).fillna(0).astype(float)
        atr = ind["atr"].reindex(sub.index).astype(float).fillna(method="ffill").fillna(0)
        ret1 = close.pct_change().fillna(0)
        ret5 = close.pct_change(5).fillna(0)
        high20_prev = close.rolling(20, min_periods=5).max().shift(1)
        low20_prev = close.rolling(20, min_periods=5).min().shift(1)
        buy_score = (
            (close > ma20).astype(int) * 2 +
            (ma20 > ma60).astype(int) * 2 +
            (macd > sig).astype(int) * 2 +
            ((rsi >= 45) & (rsi <= 68)).astype(int) +
            (vr >= 1.35).astype(int) * 2 +
            ((close > high20_prev) | ((close.shift(1) < ma20.shift(1)) & (close > ma20))).astype(int) * 2 +
            (ret5 > 0.03).astype(int)
        )
        sell_score = (
            (close < ma20).astype(int) * 2 +
            (macd < sig).astype(int) * 2 +
            ((close < ma60) | (close < low20_prev)).astype(int) * 2 +
            (vr >= 1.35).astype(int) * 2 +
            ((rsi < 42) | (ret1 <= -0.045)).astype(int) * 2 +
            ((close.shift(1) > ma20.shift(1)) & (close < ma20)).astype(int) * 2
        )
        # 투자 판단용 상시 신호는 과거 최댓값이 아니라 '현재 대응 가능한 최근 5봉'만 사용
        recent = sub.index[-5:]
        buy_candidates = buy_score.reindex(recent).dropna()
        sell_candidates = sell_score.reindex(recent).dropna()
        signals = []
        if not buy_candidates.empty and float(buy_candidates.max()) >= 9:
            dt = buy_candidates.idxmax()
            signals.append((dt, "buy", float(buy_candidates.loc[dt])))
        if not sell_candidates.empty and float(sell_candidates.max()) >= 9:
            dt = sell_candidates.idxmax()
            signals.append((dt, "sell", float(sell_candidates.loc[dt])))
        # 고급 엘리트 기법 조합이 강하면 최근봉에 긴급 신호 보강
        adv = compute_elite_advanced_techniques(df, ind)
        if float(adv.get("score_adj", 0)) >= 14 and adv.get("buy"):
            signals.append((sub.index[-1], "buy", min(12.0, 9.0 + float(adv.get("score_adj", 0)) / 4)))
        if float(adv.get("score_adj", 0)) <= -14 and adv.get("sell"):
            signals.append((sub.index[-1], "sell", min(12.0, 9.0 + abs(float(adv.get("score_adj", 0))) / 4)))
        # 최근성 우선, 최대 2개만 상시 표시
        signals = sorted(signals, key=lambda x: pd.Timestamp(x[0]), reverse=True)[:2]
        for dt, kind, score in signals:
            try:
                price = float(close.loc[dt])
                a = float(atr.loc[dt]) if np.isfinite(float(atr.loc[dt])) and float(atr.loc[dt]) > 0 else price * 0.02
                if kind == "buy":
                    y = price - a * 0.8
                    text = f"<b>🚀 긴급 매수사인</b><br>아주 좋은 매수기회 포착<br>추세·거래량·MACD 동시 확인<br>Elite Score {score:.0f}/12"
                    col = P["up"]
                    symbol = "triangle-up"
                    ay = -105
                else:
                    y = price + a * 0.8
                    text = f"<b>🚨 긴급 매도사인</b><br>손절/비중축소 필요 신호<br>지지 이탈·거래량·모멘텀 악화<br>Risk Score {score:.0f}/12"
                    col = P["dn"]
                    symbol = "triangle-down"
                    ay = 105
                fig.add_trace(go.Scatter(
                    x=[dt], y=[y], mode="markers", showlegend=False,
                    marker=dict(symbol=symbol, size=18, color=col, line=dict(color="#ffffff", width=1.4)),
                    hovertemplate=text.replace("<br>", "<br>") + "<extra></extra>"), row=1, col=1)
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_027] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_027_MAIN_add_elite_confluence_action_signals] 메인: 긴급 매수/매도 컨플루언스 신호 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(x=dt, y=y, xref="x", yref="y", text=text,
                    showarrow=True, arrowhead=2, ax=(-180 if kind == "buy" else -210), ay=ay,
                    font=dict(size=11, color=col, family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.94)", bordercolor=col, borderwidth=1.6, borderpad=5)
            except Exception:
                continue
    except Exception:
        return fig
    return fig


# [CHART_TITLE_SEARCH_FUNC] 차트제목검색: 메인 차트 / 긴급 매수·매도 풍선 상단 배치
# [POSFUNC_ROUTE_CALLOUTS] 긴급 매수/매도 풍선 상단 배치 엔진: top_slots의 좌표 배열을 조정합니다.
def route_callouts_to_right_blank_space(fig, df: pd.DataFrame, ind: Dict, mobile: bool = False):
    """풍선 도움말 분산 배치 엔진 v4.

    - 차트 플롯 영역을 줄이지 않습니다. 즉 차트는 화면을 최대한 크게 사용합니다.
    - 이벤트 위치 기준으로 왼쪽/가운데/오른쪽을 판정합니다.
    - 왼쪽 이벤트: 박스를 왼쪽 밖/왼쪽 위아래로 이동
    - 가운데 이벤트: 박스를 차트 위쪽/아래쪽으로 이동
    - 오른쪽 이벤트: 박스를 오른쪽 밖/오른쪽 위아래로 이동
    - ax/ay 픽셀 오프셋을 사용해 차트 위를 직접 덮는 면적을 줄이고, 화살표로 연결합니다.
    """
    try:
        if df is None or df.empty:
            return None
        start_dt = pd.Timestamp(df.index[0])
        last_dt = pd.Timestamp(df.index[-1])
        span_days = max((last_dt - start_dt).days, 30)
        # 차트 자체는 원래 범위를 유지하되, 우측 최근 이벤트 화살표가 잘리지 않도록 아주 소폭만 확장
        future_end = last_dt + pd.Timedelta(days=int(span_days * (0.035 if not mobile else 0.025)))

        # v23.2: 차트 폭을 줄이지 않습니다. 도움말은 위/아래 여백으로 분산합니다.
        # 이전 버전의 우측 레일(domain 축소)은 캔들/지표가 작아지거나 매물대만 부각되는 문제를 만들 수 있어 제거했습니다.

        routed_keywords = [
            "거래량", "MACD", "RSI", "스마트머니", "순유입", "순유출", "골든크로스", "데스크로스",
            "전문가", "방어존", "저항존", "급등", "수급", "Fib", "돌파", "이탈", "과열", "과매도",
            "오더블록", "CHoCH", "투매", "스프링", "매수세", "매도압력", "0선", "Divergence", "전환",
            "모멘텀", "매수", "매도", "지지", "저항", "분기", "반응", "구조", "패턴", "소화", "압력",
        ]
        exclude_keywords = [
            "① ", "② ", "③ ", "④ ", "⑤ ", "매물대</b>", "가격대별 매물대",
            "POC ", "VAH", "VAL", "현재가", "매물중심", "MA20", "MA60", "MA120", "VWAP",
        ]

        def is_actionable_text(txt: str) -> bool:
            """차트 위에 상시 표시할 최우선 신호만 선별.

            사용자가 요청한 기준에 맞춰 상시 풍선도움말은 아래 2종류만 허용합니다.
            1) 🚀 긴급 매수사인: 아주 좋은 매수기회
            2) 🚨 긴급 매도사인: 손절/비중축소가 필요한 급박한 위험

            그 외 일반 기술 설명은 차트 위 박스로 띄우지 않고 hover 표식으로 전환합니다.
            """
            t = html.unescape(str(txt)).replace(" ", "")
            return ("긴급매수사인" in t) or ("강력매수사인" in t) or ("긴급매도사인" in t) or ("긴급매도/손절사인" in t)

        def event_fraction(ann) -> float:
            try:
                x = pd.Timestamp(getattr(ann, "x"))
                return float((x - start_dt).days / max(span_days, 1))
            except Exception:
                return 0.75

        annotations = list(fig.layout.annotations) if fig.layout.annotations else []
        groups = {}
        paper_boxes = []

        # 과거 이벤트는 상시 설명 박스를 숨기고, 작은 표식 + hover 도움말로 전환합니다.
        # 투자 대응에 직접 필요한 최근 구간만 상시 박스로 남깁니다.
        recent_bars = min(60, max(20, int(len(df) * 0.18)))
        recent_cutoff = pd.Timestamp(df.index[-recent_bars]) if len(df) >= recent_bars else pd.Timestamp(df.index[0])

        def clean_hover_text(txt: str) -> str:
            try:
                out = html.unescape(str(txt))
                out = re.sub(r"<br\s*/?>", "<br>", out, flags=re.IGNORECASE)
                out = re.sub(r"</?b>|</?strong>", "", out, flags=re.IGNORECASE)
                out = re.sub(r"<[^>]+>", "", out)
                out = out.replace("\n", "<br>")
                return out.strip()
            except Exception:
                return str(txt)

        def yref_to_row(yref: str) -> int:
            return {"y": 1, "y2": 2, "y3": 3, "y4": 3, "y5": 4, "y6": 5}.get(yref, 1)

        def add_hover_marker_for_old_annotation(ann, yref: str, text: str):
            try:
                x0 = getattr(ann, "x", None)
                y0 = getattr(ann, "y", None)
                if x0 is None or y0 is None:
                    return
                border_col = getattr(ann, "bordercolor", None) or P["accent"]
                row = yref_to_row(yref)
                # 과거 표식은 작고 선명한 정보 아이콘만 남김
                marker_symbol = "check" if row == 1 else "circle-open"
                fig.add_trace(go.Scatter(
                    x=[x0], y=[y0], mode="markers",
                    marker=dict(size=10 if row == 1 else 8, symbol=marker_symbol,
                                color="rgba(5,9,17,0.25)", line=dict(color=border_col, width=2.0)),
                    showlegend=False,
                    hovertemplate=f"<b>과거 신호</b><br>{clean_hover_text(text)}<br><span style='color:#9db4cf'>마우스를 올리면 상세 설명을 확인할 수 있습니다.</span><extra></extra>",
                    name="과거 신호"),
                    row=row, col=1, secondary_y=False if row == 3 else None)
            except TypeError:
                try:
                    fig.add_trace(go.Scatter(
                        x=[getattr(ann, "x", None)], y=[getattr(ann, "y", None)], mode="markers",
                        marker=dict(size=9, symbol="circle-open", line=dict(color=P["accent"], width=2.0)),
                        showlegend=False,
                        hovertemplate=f"<b>과거 신호</b><br>{clean_hover_text(text)}<extra></extra>"),
                        row=yref_to_row(yref), col=1)
                except Exception:
                    pass
            except Exception:
                pass

        for ann in annotations:
            try:
                text = str(getattr(ann, "text", ""))
                if not text or any(k in text for k in exclude_keywords):
                    continue
                if not any(k in text for k in routed_keywords):
                    continue
                xref = str(getattr(ann, "xref", ""))
                yref = str(getattr(ann, "yref", ""))
                if xref == "x" and yref in ["y", "y2", "y3", "y4", "y5", "y6"]:
                    try:
                        event_dt = pd.Timestamp(getattr(ann, "x"))
                    except Exception:
                        event_dt = last_dt
                    if event_dt < recent_cutoff:
                        add_hover_marker_for_old_annotation(ann, yref, text)
                        ann.update(visible=False)
                        continue
                    # 최근 신호라도 매수/매도 대응성이 강하지 않으면 상시 풍선에서 제외하고 hover 표식으로 전환
                    if not is_actionable_text(text):
                        add_hover_marker_for_old_annotation(ann, yref, text)
                        ann.update(visible=False)
                        continue
                    f = event_fraction(ann)
                    zone = "left" if f < 0.34 else "right" if f > 0.66 else "middle"
                    groups.setdefault((yref, zone), []).append(ann)
                elif xref == "paper" and yref == "paper":
                    if is_actionable_text(text):
                        paper_boxes.append(ann)
                    else:
                        ann.update(visible=False)
            except Exception:
                continue

        # 픽셀 오프셋 패턴. 이벤트 지점에서 박스가 어느 방향으로 떨어질지 결정.
        # 모든 풍선 도움말/현재가 정보 박스는 차트나 거래량을 가리지 않도록 상단 여백으로 올립니다.
        if mobile:
        # [ROUTE_CALLOUT_TOP_SLOTS_MOBILE] 모바일 긴급 풍선 상단 슬롯 좌표 배열: 각 (x,y)를 개별 수정하세요.
            top_slots = [(0.12, 1.16), (0.34, 1.16), (0.56, 1.16), (0.78, 1.16), (0.22, 1.08), (0.46, 1.08), (0.70, 1.08), (0.88, 1.08)]
        else:
        # [ROUTE_CALLOUT_TOP_SLOTS_PC] PC 긴급 풍선 상단 슬롯 좌표 배열: 각 (x,y)를 개별 수정하세요.
            top_slots = [(0.10, 1.18), (0.26, 1.18), (0.42, 1.18), (0.58, 1.18), (0.74, 1.18), (0.90, 1.18), (0.18, 1.09), (0.36, 1.09), (0.54, 1.09), (0.72, 1.09), (0.88, 1.09)]

        top_all = []
        for (yref, zone), anns in groups.items():
            anns = sorted(anns, key=event_fraction)
            top_all.extend(anns)

        for i, ann in enumerate(sorted(top_all, key=event_fraction)):
            xf, yf = top_slots[i % len(top_slots)]
            cycle = i // len(top_slots)
            if cycle:
                yf -= (0.09 if not mobile else 0.07) * cycle
            xf = float(np.clip(xf, 0.08 if not mobile else 0.10, 0.92 if not mobile else 0.90))
            yf = float(np.clip(yf, 0.86 if not mobile else 0.88, 1.18 if not mobile else 1.16))
            ann.update(
                x=xf,
                y=yf,
                xref="paper",
                yref="paper",
                showarrow=True,
                axref="pixel",
                ayref="pixel",
                ax=0,
                ay=32 if not mobile else 22,
                xanchor="center",
                yanchor="bottom",
                align="center",
                arrowwidth=1.10,
                arrowsize=0.78,
                arrowhead=2,
                arrowcolor=getattr(ann, "bordercolor", None) or "rgba(226,236,248,0.72)",
                bgcolor=getattr(ann, "bgcolor", None) or "rgba(5,9,17,0.92)",
                borderwidth=max(float(getattr(ann, "borderwidth", 1) or 1), 1),
                borderpad=4,
            )

        # paper 좌표 박스(전문가 판독 등)도 차트 내부가 아니라 상단 여백으로 이동
        # [ROUTE_CALLOUT_PAPER_BOXES] route_callouts_to_right_blank_space()의 paper 박스 최종 위치: x/y 값을 조정하세요.
        for i, ann in enumerate(paper_boxes):
            ann.update(
                x=0.50,
                y=0.98 - i * (0.080 if not mobile else 0.065),
                xref="paper",
                yref="paper",
                showarrow=False,
                xanchor="center",
                yanchor="bottom",
                align="center",
                bgcolor=getattr(ann, "bgcolor", None) or "rgba(5,9,17,0.92)",
                borderwidth=max(float(getattr(ann, "borderwidth", 1) or 1), 1),
                borderpad=5,
            )

        return future_end
    except Exception:
        try:
            return pd.Timestamp(df.index[-1])
        except Exception:
            return None


def infer_forward_index(index, periods: int = 26):
    """현재 차트 인덱스 뒤에 붙일 미래 x축 좌표를 안전하게 생성합니다.

    일목균형표 선행스팬은 원래 26봉 앞에 표시되므로 메인차트에서만 소폭 미래 구간을 사용합니다.
    일봉/주봉/월봉/분봉 모두 최근 인덱스 간격의 중앙값을 기준으로 자동 추정합니다.
    """
    try:
        if index is None or len(index) == 0:
            return pd.Index([])
        idx = pd.DatetimeIndex(index)
        last = pd.Timestamp(idx[-1])
        if len(idx) >= 2:
            diffs = pd.Series(idx).diff().dropna()
            diffs = diffs[diffs > pd.Timedelta(0)]
            step = diffs.tail(20).median() if not diffs.empty else pd.Timedelta(days=1)
        else:
            step = pd.Timedelta(days=1)
        if pd.isna(step) or step <= pd.Timedelta(0):
            step = pd.Timedelta(days=1)
        return pd.DatetimeIndex([last + step * i for i in range(1, periods + 1)])
    except Exception:
        try:
            last = index[-1]
            return pd.Index([last for _ in range(periods)])
        except Exception:
            return pd.Index([])


def calc_ichimoku_components(df: pd.DataFrame, forward_periods: int = 26) -> Dict[str, pd.Series]:
    """메인차트용 일목균형표 구성요소 계산.

    - 전환선: 9봉 최고/최저 중간값
    - 기준선: 26봉 최고/최저 중간값
    - 선행스팬1/2: 26봉 앞에 표시
    - 후행스팬: 종가를 26봉 뒤로 표시
    """
    high = df["High"].astype(float)
    low = df["Low"].astype(float)
    close = df["Close"].astype(float)
    tenkan = (high.rolling(9, min_periods=5).max() + low.rolling(9, min_periods=5).min()) / 2
    kijun = (high.rolling(26, min_periods=10).max() + low.rolling(26, min_periods=10).min()) / 2
    span_a_raw = (tenkan + kijun) / 2
    span_b_raw = (high.rolling(52, min_periods=20).max() + low.rolling(52, min_periods=20).min()) / 2
    future_index = infer_forward_index(df.index, forward_periods)
    extended_index = df.index.append(future_index)
    span_a = pd.Series(np.nan, index=extended_index, dtype=float)
    span_b = pd.Series(np.nan, index=extended_index, dtype=float)
    # 26봉 앞에 표시: extended_index[26:] 길이는 원본 df 길이와 같습니다.
    try:
        span_a.iloc[forward_periods:forward_periods + len(span_a_raw)] = span_a_raw.values
        span_b.iloc[forward_periods:forward_periods + len(span_b_raw)] = span_b_raw.values
    except Exception:
        pass
    chikou = close.shift(-forward_periods)
    return {
        "tenkan": tenkan,
        "kijun": kijun,
        "span_a": span_a,
        "span_b": span_b,
        "chikou": chikou,
        "future_index": future_index,
        "extended_index": extended_index,
    }



# [CHART_TITLE_SEARCH_FUNC] 차트제목검색: 메인 차트 / 일목 구름대
# [POSFUNC_MAIN_ICHIMOKU] 메인 일목 상태 배지/구름 위치: add_main_ichimoku_overlay() 내부 일목 배지 x/y와 선행스팬 x_end를 조정합니다.
def add_main_ichimoku_overlay(fig, df: pd.DataFrame, mobile: bool = False):
    """메인차트의 '일목 구름대' 체크박스가 켜졌을 때 실제 일목 구름대를 표시합니다.

    기존 버그: show_ichimoku 인자가 render_main_chart로 전달되지만, 메인차트 내부에서 한 번도 사용되지 않아
    체크박스를 켜도 일목 전환선/기준선/선행구름/후행스팬이 그려지지 않았습니다.
    """
    labels = []
    x_end = df.index[-1]
    try:
        ichi = calc_ichimoku_components(df, 26)
        tenkan = ichi["tenkan"]
        kijun = ichi["kijun"]
        span_a = ichi["span_a"]
        span_b = ichi["span_b"]
        chikou = ichi["chikou"]
        if len(ichi["future_index"]):
            # 미래 26봉 전체를 너무 크게 열면 오른쪽 공백처럼 보이므로, 일목이 켜진 경우에만 필요한 만큼만 확장합니다.
            x_end = ichi["future_index"][-1]

        bull = span_a >= span_b
        bear = span_a < span_b
        bull_low = span_b.where(bull)
        bull_high = span_a.where(bull)
        bear_low = span_a.where(bear)
        bear_high = span_b.where(bear)

        # 양운/음운 구름대: fill='tonexty' 특성상 아래 경계 → 위 경계 순서로 그립니다.
        fig.add_trace(go.Scatter(x=bull_low.index, y=bull_low, mode="lines", line=dict(color="rgba(0,0,0,0)", width=0.1), showlegend=False, hoverinfo="skip", name="일목 양운 하단"), row=1, col=1)
        fig.add_trace(go.Scatter(x=bull_high.index, y=bull_high, mode="lines", line=dict(color="rgba(0,230,118,0.35)", width=0.8), fill="tonexty", fillcolor="rgba(0,230,118,0.16)", showlegend=False, hovertemplate="<b>일목 양운</b><br>%{y:,.0f}<extra></extra>", name="일목 양운"), row=1, col=1)
        fig.add_trace(go.Scatter(x=bear_low.index, y=bear_low, mode="lines", line=dict(color="rgba(0,0,0,0)", width=0.1), showlegend=False, hoverinfo="skip", name="일목 음운 하단"), row=1, col=1)
        fig.add_trace(go.Scatter(x=bear_high.index, y=bear_high, mode="lines", line=dict(color="rgba(255,77,109,0.35)", width=0.8), fill="tonexty", fillcolor="rgba(255,77,109,0.13)", showlegend=False, hovertemplate="<b>일목 음운</b><br>%{y:,.0f}<extra></extra>", name="일목 음운"), row=1, col=1)

        # 경계선/전환선/기준선/후행스팬
        fig.add_trace(go.Scatter(x=df.index, y=tenkan, mode="lines", line=dict(color="#fb923c", width=1.75), name="일목 전환선", showlegend=False, hovertemplate="전환선 %{y:,.0f}<extra></extra>"), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=kijun, mode="lines", line=dict(color="#818cf8", width=1.75), name="일목 기준선", showlegend=False, hovertemplate="기준선 %{y:,.0f}<extra></extra>"), row=1, col=1)
        fig.add_trace(go.Scatter(x=span_a.index, y=span_a, mode="lines", line=dict(color="#00e676", width=1.3, dash="solid"), name="선행스팬1", showlegend=False, hovertemplate="선행스팬1 %{y:,.0f}<extra></extra>"), row=1, col=1)
        fig.add_trace(go.Scatter(x=span_b.index, y=span_b, mode="lines", line=dict(color="#ff4d6d", width=1.3, dash="solid"), name="선행스팬2", showlegend=False, hovertemplate="선행스팬2 %{y:,.0f}<extra></extra>"), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=chikou, mode="lines", line=dict(color="#e040fb", width=1.55, dash="dot"), name="후행스팬", showlegend=False, hovertemplate="후행스팬 %{y:,.0f}<extra></extra>"), row=1, col=1)

        try:
            t = float(tenkan.dropna().iloc[-1]); k = float(kijun.dropna().iloc[-1])
            labels.extend([
                {"y": t, "text": f"전환 {t:,.0f}", "color": "#fb923c", "text_color": "#111111", "bgcolor": "rgba(251,146,60,0.95)", "font_size": 8, "priority": 2},
                {"y": k, "text": f"기준 {k:,.0f}", "color": "#818cf8", "text_color": "#ffffff", "bgcolor": "rgba(99,102,241,0.90)", "font_size": 8, "priority": 2},
            ])
        except Exception:
            pass

        try:
            last_a = float(span_a.dropna().iloc[-1]); last_b = float(span_b.dropna().iloc[-1])
            cloud_state = "양운" if last_a >= last_b else "음운"
            cloud_color = "#00e676" if last_a >= last_b else "#ff4d6d"
            # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_028] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_028_MAIN_add_main_ichimoku_overlay] 메인 일목: 일목 양운/음운 상태 배지 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(
                x=0.50 if not mobile else 0.46, y=1.010, xref="paper", yref="paper",
                text=f"<b>☁ 일목 {cloud_state}</b><br><span style='font-size:9px'>전환·기준·선행구름·후행스팬 표시</span>",
                showarrow=False, xanchor="center", yanchor="top", align="center",
                font=dict(size=10 if not mobile else 9, color=cloud_color, family=FONT_MONO),
                bgcolor="rgba(5,9,17,0.78)", bordercolor=cloud_color, borderwidth=1.0, borderpad=4,
            )
        except Exception:
            pass
    except Exception:
        return fig, x_end, labels
    return fig, x_end, labels



def _safe_last_float(series, default=np.nan):
    try:
        ser = pd.to_numeric(pd.Series(series), errors="coerce").dropna()
        return float(ser.iloc[-1]) if not ser.empty else float(default)
    except Exception:
        return float(default)


def build_main_subchart_panel_notes(df: pd.DataFrame, ind: Dict, show_squeeze: bool = True) -> Dict[str, str]:
    """메인 Plotly 서브차트별 하단 해설 문구 생성."""
    try:
        close = ind.get("close", df["Close"]).astype(float)
        price = float(close.iloc[-1])
        prev = float(close.iloc[-2]) if len(close) > 1 else price
        ma20 = _safe_last_float(ind.get("ma20", close))
        ma60 = _safe_last_float(ind.get("ma60", close))
        ema200 = _safe_last_float(ind.get("ema200", close))
        avwap = _safe_last_float(ind.get("avwap", pd.Series([np.nan])))
        st_dir = int(ind.get("trend_dir", pd.Series([1])).iloc[-1]) if "trend_dir" in ind else (1 if price >= ma20 else -1)
        vr = _safe_last_float(ind.get("vol_ratio", pd.Series([np.nan])))
        vol = _safe_last_float(ind.get("vol", df.get("Volume", pd.Series([0]))))
        vol20 = _safe_last_float(ind.get("vol20", pd.Series([np.nan])))
        macd = _safe_last_float(ind.get("macd", pd.Series([np.nan])))
        sig = _safe_last_float(ind.get("signal", pd.Series([np.nan])))
        hist = _safe_last_float(ind.get("hist", pd.Series([np.nan])))
        rsi = _safe_last_float(ind.get("rsi", pd.Series([np.nan])))
        mfi = _safe_last_float(ind.get("mfi", pd.Series([np.nan])))
        stoch_k = _safe_last_float(ind.get("stoch_k", pd.Series([np.nan])))
        sqz_on = bool(ind.get("sqz_on", pd.Series([False])).fillna(False).iloc[-1]) if "sqz_on" in ind else False
        sqz_val = _safe_last_float(ind.get("sqz_val", pd.Series([np.nan])))

        trend_state = "상승 정배열 우위" if price > ma20 > ma60 else "하락/방어 우위" if price < ma20 < ma60 else "혼조·확인 구간"
        avwap_state = "AVWAP 위: 매수자 평균단가 우위" if np.isfinite(avwap) and price >= avwap else "AVWAP 아래: 매물 부담 확인" if np.isfinite(avwap) else "AVWAP 데이터 제한"
        price_note = f"의미: 가격·추세·방어선 종합. 결과: {trend_state}, SuperTrend {'매수' if st_dir > 0 else '매도'}, EMA200 {'상회' if price >= ema200 else '하회' if np.isfinite(ema200) else '확인제한'}. 의견: {avwap_state}."

        if np.isfinite(vr):
            if vr >= 1.6:
                vol_state = f"거래량 {vr:.2f}배: 에너지 급증"
                vol_opinion = "상승봉이면 돌파 신뢰, 하락봉이면 물량출회 경계"
            elif vr <= 0.6:
                vol_state = f"거래량 {vr:.2f}배: 거래 건조"
                vol_opinion = "방향 확정 전 추격보다 대기"
            else:
                vol_state = f"거래량 {vr:.2f}배: 평균권"
                vol_opinion = "가격 신호 확인용 보조 지표"
        else:
            vol_state = "거래량 배율 계산 제한"; vol_opinion = "거래량 데이터 확인 필요"
        volume_note = f"의미: 돌파/이탈의 진짜 힘 확인. 결과: {vol_state}. 의견: {vol_opinion}."

        f = ind.get("foreign_net", pd.Series(0.0, index=df.index)).reindex(df.index).fillna(0).astype(float)
        inst = ind.get("institution_net", pd.Series(0.0, index=df.index)).reindex(df.index).fillna(0).astype(float)
        indiv = ind.get("individual_net", pd.Series(0.0, index=df.index)).reindex(df.index).fillna(0).astype(float)
        has_flow = float(f.abs().sum() + inst.abs().sum() + indiv.abs().sum()) > 0
        if has_flow:
            smart5 = float((f + inst).tail(5).sum())
            flow_state = "외국인·기관 5봉 순유입" if smart5 > 0 else "외국인·기관 5봉 순유출" if smart5 < 0 else "수급 중립"
            flow_opinion = "가격 상승과 동반되면 신뢰도 상승, 가격 하락과 동반되면 방어 필요"
        else:
            flow_state = "수급 데이터 없음/제한"
            flow_opinion = "해당 패널은 기준선으로만 보고 가격·거래량을 우선"
        flow_note = f"의미: 누가 사고 파는지 확인. 결과: {flow_state}. 의견: {flow_opinion}."

        macd_state = "MACD가 Signal 위: 상방 모멘텀" if np.isfinite(macd) and np.isfinite(sig) and macd > sig else "MACD가 Signal 아래: 하방 압력" if np.isfinite(macd) and np.isfinite(sig) else "MACD 계산 제한"
        hist_state = "히스토그램 양수" if np.isfinite(hist) and hist > 0 else "히스토그램 음수" if np.isfinite(hist) and hist < 0 else "히스토그램 중립"
        macd_note = f"의미: 추세 전환과 가속도 확인. 결과: {macd_state}, {hist_state}. 의견: 0선 위/Signal 상회가 유지되면 보유 우위, 꺾이면 익절·방어 확인."

        if np.isfinite(rsi):
            if rsi >= 70:
                rsi_state = f"RSI {rsi:.1f}: 과열권"
                rsi_op = "추격보다 분할익절/눌림 대기"
            elif rsi <= 30:
                rsi_state = f"RSI {rsi:.1f}: 과매도권"
                rsi_op = "반등 가능성은 있으나 가격 회복 확인 필요"
            elif rsi >= 50:
                rsi_state = f"RSI {rsi:.1f}: 중립 이상"
                rsi_op = "상승 추세 유지에 우호적"
            else:
                rsi_state = f"RSI {rsi:.1f}: 중립 이하"
                rsi_op = "모멘텀 회복 확인 전 보수적 접근"
        else:
            rsi_state = "RSI 데이터 제한"; rsi_op = "지표 확인 필요"
        add_mfi = f", MFI {mfi:.1f}" if np.isfinite(mfi) else ""
        add_stoch = f", StochRSI {stoch_k:.1f}" if np.isfinite(stoch_k) else ""
        rsi_note = f"의미: 과열·침체와 매수 강도 확인. 결과: {rsi_state}{add_mfi}{add_stoch}. 의견: {rsi_op}."

        sqz_note = ""
        if show_squeeze:
            if np.isfinite(sqz_val):
                if sqz_on:
                    sqz_state = f"스퀴즈 ON, 값 {sqz_val:.2f}: 변동성 압축"
                    sqz_op = "방향성 폭발 전 대기 구간, 돌파 방향 확인 필요"
                elif sqz_val > 0:
                    sqz_state = f"스퀴즈 해제, 양수 {sqz_val:.2f}: 상방 가속"
                    sqz_op = "가격·거래량 동반 시 추세 추종 가능"
                elif sqz_val < 0:
                    sqz_state = f"스퀴즈 해제, 음수 {sqz_val:.2f}: 하방 가속"
                    sqz_op = "반등 전 방어 우선"
                else:
                    sqz_state = "스퀴즈 중립"; sqz_op = "방향 확인 필요"
            else:
                sqz_state = "스퀴즈 데이터 제한"; sqz_op = "보조 확인 제한"
            sqz_note = f"의미: 변동성 압축 후 방향성 폭발 감지. 결과: {sqz_state}. 의견: {sqz_op}."

        return {"price": price_note, "volume": volume_note, "flow": flow_note, "macd": macd_note, "rsi": rsi_note, "squeeze": sqz_note}
    except Exception as e:
        base = f"패널별 분석 생성 제한: {e}"
        return {"price": base, "volume": base, "flow": base, "macd": base, "rsi": base, "squeeze": base}


def add_panel_bottom_note(fig, axis_name: str, title: str, note: str, color: str = "#9db4cf", mobile: bool = False):
    """각 Plotly 서브차트 X축 좌표보다 아래쪽에 패널 전용 의미/의견/분석 결과를 표시합니다."""
    try:
        if not note:
            return fig
        dom = getattr(fig.layout, axis_name).domain
        bottom = float(dom[0]) if dom and len(dom) == 2 else 0.0
        clean_note = re.sub(r"\s+", " ", str(note)).strip()
        max_len = 112 if mobile else 165
        if len(clean_note) > max_len:
            clean_note = clean_note[:max_len - 1] + "…"

        # X축 날짜/가격 좌표를 가리지 않도록 패널 영역 안이 아니라
        # 해당 패널의 x축 좌표보다 아래쪽(음수 yshift)으로 내립니다.
        # y=bottom은 패널 하단축 기준, yshift<0은 그 축 아래쪽입니다.
        fig.add_annotation(
            x=0.008, xref="paper",
            y=bottom, yref="paper",
            yshift=(-34 if not mobile else -26),
            text=f"<b>패널해설 · {esc(title)}</b><br><span style='font-size:{8 if mobile else 9}px;color:#b7c9dc'>{esc(clean_note)}</span>",
            showarrow=False,
            xanchor="left", yanchor="top", align="left",
            font=dict(size=(8 if mobile else 9), color=color, family=FONT_MONO),
            bgcolor="rgba(5,9,17,0.86)", bordercolor="rgba(99,179,237,0.24)", borderwidth=1, borderpad=4,
            opacity=0.96,
        )
    except Exception:
        pass
    return fig


def add_main_subchart_bottom_notes(fig, df: pd.DataFrame, ind: Dict, show_squeeze: bool = True, mobile: bool = False):
    """메인 Plotly 차트의 각 서브패널 X축 좌표 아래에 개별 해석 노트를 삽입합니다."""
    # 마지막 패널의 해설이 차트 바깥 하단으로 내려가도 잘리지 않도록 하단 margin 확보
    try:
        m = fig.layout.margin or {}
        cur_l = int(getattr(m, "l", None) or (m.get("l", 45) if isinstance(m, dict) else 45))
        cur_r = int(getattr(m, "r", None) or (m.get("r", 24) if isinstance(m, dict) else 24))
        cur_t = int(getattr(m, "t", None) or (m.get("t", 90) if isinstance(m, dict) else 90))
        cur_b = int(getattr(m, "b", None) or (m.get("b", 70) if isinstance(m, dict) else 70))
        fig.update_layout(margin=dict(l=cur_l, r=cur_r, t=cur_t, b=max(cur_b, 128 if not mobile else 106)))
    except Exception:
        pass
    notes = build_main_subchart_panel_notes(df, ind, show_squeeze=show_squeeze)
    fig = add_panel_bottom_note(fig, "yaxis", "가격·추세", notes.get("price", ""), color=P["accent"], mobile=mobile)
    fig = add_panel_bottom_note(fig, "yaxis2", "거래량", notes.get("volume", ""), color=P["warn"], mobile=mobile)
    fig = add_panel_bottom_note(fig, "yaxis3", "수급", notes.get("flow", ""), color="#ffd166", mobile=mobile)
    fig = add_panel_bottom_note(fig, "yaxis5", "MACD", notes.get("macd", ""), color="#22d3ee", mobile=mobile)
    fig = add_panel_bottom_note(fig, "yaxis6", "RSI·MFI", notes.get("rsi", ""), color="#e879f9", mobile=mobile)
    if show_squeeze:
        fig = add_panel_bottom_note(fig, "yaxis7", "Squeeze", notes.get("squeeze", ""), color="#00d4a8", mobile=mobile)
    return fig




# [CHART_TITLE_SEARCH_FUNC] 차트제목검색: 메인 차트
# [POSFUNC_MAIN_CHART] 메인차트 개별 박스/풍선 위치 시작점: render_main_chart() 안의 BOXPOS_MAIN_* 주석들을 검색하세요.
def render_main_chart(df, ind, title, show_bb=True, show_sr=True, show_pivot=True, show_price_labels=True, show_vp=True, main_fib=None, touch_map=None, mobile=False, candle_type="기본 캔들", show_supertrend=True, show_squeeze=True, show_ichimoku=True, show_keltner=True, show_donchian=True, show_psar=True, show_avwap=True, show_cpr=True, show_chandelier=True, show_zlema=True):
    # [메인차트-튜닝] 메인차트 전용 튜닝 함수
    # 초보자 안내: 메인 차트를 그리는 핵심 함수입니다.
    # - title: 차트 제목
    # - show_bb: 볼린저밴드 표시 여부
    # - show_sr: 지지/저항선 표시 여부
    # - show_price_labels: 우측 가격라벨 표시 여부
    # - mobile: 모바일 모드
    # - 아래 update_layout의 height / margin / font 값을 바꾸면 전체 차트 느낌이 크게 달라집니다.
    try:
        elite_data = detect_smc_and_vsa(df, lookback=140)
    except Exception:
        elite_data = {'signals': [], 'lines': [], 'zones': []}
    num_rows = 6 if show_squeeze else 5
    if show_squeeze:
        fig = make_subplots(rows=6, cols=1, shared_xaxes=True, vertical_spacing=(0.052 if not mobile else 0.042), row_heights=[0.38, 0.09, 0.09, 0.11, 0.11, 0.14], specs=[[{}], [{}], [{"secondary_y": True}], [{}], [{}], [{}]])
    else:
        fig = make_subplots(rows=5, cols=1, shared_xaxes=True, vertical_spacing=(0.082 if not mobile else 0.070), row_heights=[0.43, 0.12, 0.12, 0.15, 0.17], specs=[[{}], [{}], [{"secondary_y": True}], [{}], [{}]])
    cp = float(ind["close"].iloc[-1])
    main_x_end = df.index[-1]
    price_label_items = []
    if candle_type == "하이킨아시 캔들":
        ha_close = (df["Open"] + df["High"] + df["Low"] + df["Close"]) / 4
        ha_open = pd.Series(index=df.index, dtype=float)
        ha_open.iloc[0] = (df["Open"].iloc[0] + df["Close"].iloc[0]) / 2
        for i in range(1, len(df)):
            ha_open.iloc[i] = (ha_open.iloc[i-1] + ha_close.iloc[i-1]) / 2
        ha_high = pd.concat([df["High"], ha_open, ha_close], axis=1).max(axis=1)
        ha_low = pd.concat([df["Low"], ha_open, ha_close], axis=1).min(axis=1)
        
        fig.add_trace(go.Candlestick(
            x=df.index, open=ha_open, high=ha_high, low=ha_low, close=ha_close,
            increasing_line_color=P["up"], decreasing_line_color=P["dn"],
            increasing_fillcolor="rgba(255,77,109,0.85)", decreasing_fillcolor="rgba(77,171,247,0.85)",
            showlegend=False, name="하이킨아시 캔들", opacity=0.9
        ), row=1, col=1)
    elif candle_type == "OHLC 바":
        fig.add_trace(go.Ohlc(
            x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"],
            increasing_line_color=P["up"], decreasing_line_color=P["dn"],
            showlegend=False, name="OHLC 바", opacity=0.95
        ), row=1, col=1)
    elif candle_type == "라인 차트":
        line_color = P["up"] if float(df["Close"].iloc[-1]) >= float(df["Close"].iloc[0]) else P["dn"]
        fig.add_trace(go.Scatter(
            x=df.index, y=df["Close"].astype(float), mode="lines",
            line=dict(color=line_color, width=2.2), fill="tozeroy", fillcolor="rgba(99,179,237,0.04)",
            showlegend=False, name="종가 라인",
            hovertemplate="<b>종가</b> %{y:,.0f}<br>%{x}<extra></extra>"
        ), row=1, col=1)
    elif candle_type == "Baseline 차트":
        base = ind.get("vwma20", ind.get("ma20", df["Close"])).astype(float)
        close_line = df["Close"].astype(float)
        above = close_line.where(close_line >= base)
        below = close_line.where(close_line < base)
        fig.add_trace(go.Scatter(x=df.index, y=base, mode="lines", line=dict(color="rgba(255,255,255,0.35)", width=1.1, dash="dash"), showlegend=False, name="VWMA 기준선"), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=above, mode="lines", line=dict(color=P["up"], width=2.4), fill="tonexty", fillcolor="rgba(255,77,109,0.10)", showlegend=False, name="기준선 상회"), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=below, mode="lines", line=dict(color=P["dn"], width=2.4), fill="tonexty", fillcolor="rgba(77,171,247,0.10)", showlegend=False, name="기준선 하회"), row=1, col=1)
    elif candle_type == "EMA 리본 차트":
        fig.add_trace(go.Scatter(x=df.index, y=df["Close"].astype(float), mode="lines", line=dict(color=P["accent"], width=1.9), showlegend=False, name="가격 라인"), row=1, col=1)
        for a, b, col in [("ema21", "ema50", "rgba(0,212,168,0.10)"), ("ema50", "ema200", "rgba(167,139,250,0.08)")]:
            if a in ind and b in ind:
                fig.add_trace(go.Scatter(x=df.index, y=ind[a], mode="lines", line=dict(color="rgba(255,255,255,0.01)", width=0.1), showlegend=False, hoverinfo="skip"), row=1, col=1)
                fig.add_trace(go.Scatter(x=df.index, y=ind[b], mode="lines", line=dict(color="rgba(255,255,255,0.01)", width=0.1), fill="tonexty", fillcolor=col, showlegend=False, hoverinfo="skip"), row=1, col=1)
    elif candle_type == "중공 캔들":
        inc = df["Close"].astype(float) >= df["Open"].astype(float)
        fig.add_trace(go.Candlestick(
            x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"],
            increasing_line_color=P["up"], decreasing_line_color=P["dn"],
            increasing_fillcolor="rgba(5,9,17,0.10)", decreasing_fillcolor="rgba(77,171,247,0.85)",
            showlegend=False, name="중공 캔들", opacity=0.96
        ), row=1, col=1)
    else:
        fig.add_trace(go.Candlestick(
            x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"],
            increasing_line_color=P["up"], decreasing_line_color=P["dn"],
            increasing_fillcolor="rgba(255,77,109,0.85)", decreasing_fillcolor="rgba(77,171,247,0.85)",
            showlegend=False, name="가격", opacity=0.9
        ), row=1, col=1)

    # 메인 차트 옵션: 일목 구름대
    # 기존에는 show_ichimoku 값이 전달만 되고 실제 차트에는 사용되지 않아 체크해도 아무것도 표시되지 않았습니다.
    if show_ichimoku:
        fig, main_x_end, ichimoku_label_items = add_main_ichimoku_overlay(fig, df, mobile=mobile)
        price_label_items.extend(ichimoku_label_items)

    for zone in elite_data.get('zones', []):
        fig.add_shape(type="rect", xref="x", yref="y", x0=zone['x0'], y0=zone['y0'], x1=zone['x1'], y1=zone['y1'], fillcolor=zone['color'], line_width=0, layer="below", row=1, col=1)
        try:
            # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_029] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_029_MAIN_render_main_chart] 메인: SMC 오더블록 존 라벨 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(x=zone['x1'], y=zone['y1'], xref="x", yref="y",
                               text=f"<b>{esc(zone.get('label','오더블록'))}</b>",
                               showarrow=False, xanchor="right", yanchor="top",
                               font=dict(size=10, color=P['up'] if '강세' in str(zone.get('label','')) else P['dn'], family=FONT_MONO),
                               bgcolor="rgba(5,9,17,0.82)", bordercolor=P['border2'], borderwidth=1)
        except Exception:
            pass
    for sig in elite_data.get('signals', []):
        ay_offset = 30 if sig['type'] == 'buy' else -30
        symbol = 'triangle-up' if sig['type'] == 'buy' else 'triangle-down'
        fig.add_trace(go.Scatter(x=[sig['date']], y=[sig['price']], mode='markers+text', text=[""], marker=dict(symbol=symbol, size=16, color=sig['color'], line=dict(color='#fff', width=1.5)), showlegend=False), row=1, col=1)
        dt_str = sig['date'].strftime('%Y-%m-%d %H:%M') if hasattr(sig['date'], 'strftime') else str(sig['date'])
        lbl_text = f"<b>{esc(sig.get('label','SMC'))}</b><br><span style='font-size:9px;color:#94a3b8;'>일시: {dt_str}</span><br>{esc(sig.get('desc',''))}"
        # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_030] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
        # [BOXPOS_030_MAIN_render_main_chart] 메인: SMC/VSA 신호 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
        fig.add_annotation(x=sig['date'], y=sig['price'], xref="x", yref="y",
                           text=lbl_text,
                           showarrow=True, arrowhead=2, ax=30, ay=(-42 if sig['type'] == 'buy' else 42),
                           font=dict(size=10, color=sig['color'], family=FONT_MONO),
                           bgcolor="rgba(5,9,17,0.95)", bordercolor=sig['color'], borderwidth=1.2)
    for ln in elite_data.get('lines', []):
        try:
            fig.add_trace(go.Scatter(x=[ln['x0'], ln['x1']], y=[ln['y0'], ln['y1']], mode='lines',
                                     line=dict(color=ln.get('color', P['accent']), width=2.2, dash='dot'),
                                     showlegend=False, hovertemplate=f"<b>{esc(ln.get('label','구조선'))}</b><extra></extra>"), row=1, col=1)
            # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_031] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_031_MAIN_render_main_chart] 메인: CHoCH/BOS 구조선 라벨 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(x=ln['x1'], y=ln['y1'], xref="x", yref="y", text=f"<b>{esc(ln.get('label','CHoCH/BOS'))}</b>",
                               showarrow=False, xanchor="right", yanchor="bottom",
                               font=dict(size=10, color=ln.get('color', P['accent']), family=FONT_MONO),
                               bgcolor="rgba(5,9,17,0.88)", bordercolor=ln.get('color', P['accent']), borderwidth=1)
        except Exception:
            pass
    ma_items = [("MA20", ind["ma20"], P["ma20"], 1.8, "solid"), ("MA60", ind["ma60"], P["ma60"], 1.8, "solid"), ("MA120", ind["ma120"], P["ma120"], 1.6, "solid"), ("EMA9", ind["ema9"], P["ema9"], 1.2, "dot"), ("EMA21", ind.get("ema21", ind["ma20"]), "#34d399", 1.15, "dot"), ("EMA200", ind.get("ema200", ind["ma120"]), "#a78bfa", 1.45, "dash"), ("HMA55", ind.get("hma55", ind["ma60"]), "#f0abfc", 1.35, "solid"), ("VWAP", ind["vwap"], P["vwap"], 1.4, "dot")]
    for nm, series, color, width, dash in ma_items:
        fig.add_trace(go.Scatter(x=df.index, y=series, mode="lines", name=nm, line=dict(color=color, width=width, dash=dash), showlegend=False), row=1, col=1)
    fig = add_latest_price_overlays(fig, df, ind, show_cpr=show_cpr, show_chandelier=show_chandelier, show_zlema=show_zlema, price_label_items=price_label_items)
    # ── MA 크로스오버(골든크로스/데스크로스) 표시 ──
    ma20_vals = ind["ma20"].values
    ma60_vals = ind["ma60"].values
    for i in range(max(1, len(ma20_vals) - 180), len(ma20_vals)):
        if np.isnan(ma20_vals[i]) or np.isnan(ma60_vals[i]) or np.isnan(ma20_vals[i-1]) or np.isnan(ma60_vals[i-1]):
            continue
        prev_diff = ma20_vals[i-1] - ma60_vals[i-1]
        curr_diff = ma20_vals[i] - ma60_vals[i]
        if prev_diff <= 0 and curr_diff > 0:
            dt_str = df.index[i].strftime('%Y-%m-%d %H:%M') if hasattr(df.index[i], 'strftime') else str(df.index[i])
            lbl = f"<b>✦ 골든크로스</b><br><span style='font-size:9px;color:#94a3b8;'>일시: {dt_str}</span><br>이유: 단기이평선(MA20)이 장기이평선(MA60)을 상향 돌파 ➔ <b>상승 추세 시작 가능성</b>"
            # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_032] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_032_MAIN_render_main_chart] 메인: MA 골든크로스 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(x=df.index[i], y=float(ma20_vals[i]), xref="x", yref="y",
                text=lbl, showarrow=True, arrowhead=2, arrowsize=0.8, arrowwidth=1.5,
                arrowcolor="#ffd166", ax=30, ay=-45, font=dict(size=10, color="#ffd166", family=FONT_MONO),
                bgcolor="rgba(5,9,17,0.95)", bordercolor="rgba(255,209,102,0.5)", borderwidth=1.2, row=1, col=1)
        elif prev_diff >= 0 and curr_diff < 0:
            dt_str = df.index[i].strftime('%Y-%m-%d %H:%M') if hasattr(df.index[i], 'strftime') else str(df.index[i])
            lbl = f"<b>✦ 데스크로스</b><br><span style='font-size:9px;color:#94a3b8;'>일시: {dt_str}</span><br>이유: 단기이평선(MA20)이 장기이평선(MA60)을 하향 붕괴 ➔ <b>하락 변동성 리스크 주의</b>"
            # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_033] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_033_MAIN_render_main_chart] 메인: MA 데드크로스 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(x=df.index[i], y=float(ma20_vals[i]), xref="x", yref="y",
                text=lbl, showarrow=True, arrowhead=2, arrowsize=0.8, arrowwidth=1.5,
                arrowcolor="#ff4d6d", ax=30, ay=45, font=dict(size=10, color="#ff4d6d", family=FONT_MONO),
                bgcolor="rgba(5,9,17,0.95)", bordercolor="rgba(255,77,109,0.5)", borderwidth=1.2, row=1, col=1)
    # ── MACD 크로스오버 표시 ──
    macd_vals = ind["macd"].values
    signal_vals = ind["signal"].values
    for i in range(max(1, len(macd_vals) - 180), len(macd_vals)):
        if np.isnan(macd_vals[i]) or np.isnan(signal_vals[i]) or np.isnan(macd_vals[i-1]) or np.isnan(signal_vals[i-1]):
            continue
        prev_diff = macd_vals[i-1] - signal_vals[i-1]
        curr_diff = macd_vals[i] - signal_vals[i]
        if prev_diff <= 0 and curr_diff > 0:
            # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_034] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_034_MAIN_render_main_chart] 메인 MACD: 골든크로스 삼각 표식 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(x=df.index[i], y=float(macd_vals[i]), xref="x", yref="y5",
                text="▲", showarrow=False, font=dict(size=14, color="#00d4a8"), row=4, col=1)
        elif prev_diff >= 0 and curr_diff < 0:
            # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_035] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_035_MAIN_render_main_chart] 메인 MACD: 데드크로스 삼각 표식 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(x=df.index[i], y=float(macd_vals[i]), xref="x", yref="y5",
                text="▼", showarrow=False, font=dict(size=14, color="#ff4d6d"), row=4, col=1)
    # ── RSI 과매수/과매도 구간 하이라이트 ──
    rsi_vals = ind["rsi"].values
    for i in range(max(0, len(rsi_vals) - 220), len(rsi_vals)):
        if np.isnan(rsi_vals[i]):
            continue
        if rsi_vals[i] >= 70:
            fig.add_shape(type="rect", x0=df.index[i], x1=df.index[min(i+1, len(df.index)-1)],
                y0=70, y1=100, fillcolor="rgba(77,171,247,0.08)", line_width=0, row=5, col=1)
        elif rsi_vals[i] <= 30:
            fig.add_shape(type="rect", x0=df.index[i], x1=df.index[min(i+1, len(df.index)-1)],
                y0=0, y1=30, fillcolor="rgba(255,77,109,0.08)", line_width=0, row=5, col=1)
    if show_bb:
        fig.add_trace(go.Scatter(x=df.index, y=ind["bb_upper"], mode="lines", name="볼린저 상단", line=dict(color=P["bb"], width=1.1, dash="dot"), showlegend=False), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=ind["bb_lower"], mode="lines", name="볼린저 하단", line=dict(color=P["bb"], width=1.1, dash="dot"), fill="tonexty", fillcolor="rgba(96,165,250,0.05)", showlegend=False), row=1, col=1)
    # ── 최신 트레이딩 오버레이: Keltner/Donchian/AVWAP/PSAR ──
    if show_keltner and all(k in ind for k in ["kc_upper", "kc_lower"]):
        fig.add_trace(go.Scatter(x=df.index, y=ind["kc_upper"], mode="lines", name="KC 상단", line=dict(color="rgba(251,146,60,0.55)", width=1.0, dash="dash"), showlegend=False, hovertemplate="Keltner 상단 %{y:,.0f}<extra></extra>"), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=ind["kc_lower"], mode="lines", name="KC 하단", line=dict(color="rgba(251,146,60,0.55)", width=1.0, dash="dash"), fill="tonexty", fillcolor="rgba(251,146,60,0.035)", showlegend=False, hovertemplate="Keltner 하단 %{y:,.0f}<extra></extra>"), row=1, col=1)
    if show_donchian and all(k in ind for k in ["dc_high", "dc_low"]):
        fig.add_trace(go.Scatter(x=df.index, y=ind["dc_high"], mode="lines", name="Donchian High", line=dict(color="rgba(0,212,168,0.46)", width=1.15, dash="longdash"), showlegend=False, hovertemplate="20봉 돌파선 %{y:,.0f}<extra></extra>"), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=ind["dc_low"], mode="lines", name="Donchian Low", line=dict(color="rgba(255,77,109,0.46)", width=1.15, dash="longdash"), showlegend=False, hovertemplate="20봉 이탈선 %{y:,.0f}<extra></extra>"), row=1, col=1)
    if show_avwap and "avwap" in ind:
        fig.add_trace(go.Scatter(x=df.index, y=ind["avwap"], mode="lines", name="Anchored VWAP", line=dict(color="#f472b6", width=2.15, dash="solid"), showlegend=False, hovertemplate="Anchored VWAP %{y:,.0f}<extra></extra>"), row=1, col=1)
        try:
            av = float(ind["avwap"].dropna().iloc[-1])

            # [CHART_TITLE_SEARCH: 메인 차트 / AVWAP 상세값 박스] 아래 위치값을 바꾸면 AVWAP 상세값 박스 위치가 바뀝니다.
            # 위치수정 핵심:
            #   x=df.index[-1], y=av  : 지시선이 가리키는 실제 AVWAP 마지막 값
            #   ax                    : 박스의 좌우 이동. 음수면 왼쪽, 양수면 오른쪽
            #   ay                    : 박스의 상하 이동. 음수면 위쪽, 양수면 아래쪽
            #   현재 설정 ax=-190, ay=-245 는 AVWAP 값에서 왼쪽 위 차트 상단부로 박스를 이동시킵니다.
            fig.add_annotation(
                x=df.index[-1], y=av, xref="x", yref="y",
                text=f"<b>📌 AVWAP 상세값</b><br>{av:,.0f}<br><span style='font-size:9px;color:#fbcfe8'>최근 핵심 변곡점 기준 평균 매집/매물 단가</span>",
                showarrow=True,
                arrowhead=2,
                arrowwidth=1.3,
                arrowsize=0.85,
                arrowcolor="#f472b6",
                ax=-190,
                ay=-245,
                xanchor="center",
                yanchor="bottom",
                align="center",
                font=dict(size=10, color="#f472b6", family=FONT_MONO),
                bgcolor="rgba(5,9,17,0.94)",
                bordercolor="#f472b6",
                borderwidth=1.25,
                borderpad=5,
                opacity=0.98,
            )

            # 기존 우측 라벨 방식은 오른쪽 끝에 붙어서 보이므로 사용하지 않습니다.
            # 다시 우측 라벨도 같이 보고 싶으면 아래 줄의 주석을 해제하세요.
            # price_label_items.append({"y": av, "text": f"AVWAP {av:,.0f}", "color": "#f472b6", "text_color": "#ffffff", "bgcolor": "rgba(244,114,182,0.90)", "font_size": 8, "priority": 2})
        except Exception:
            pass
    if show_psar and "psar" in ind:
        psar = ind["psar"].astype(float)
        psar_col = np.where(psar <= ind["close"].astype(float), "#00d4a8", "#ff4d6d")
        fig.add_trace(go.Scatter(x=df.index, y=psar, mode="markers", marker=dict(symbol="circle", size=4, color=psar_col), name="Parabolic SAR", showlegend=False, hovertemplate="PSAR %{y:,.0f}<extra></extra>"), row=1, col=1)
    if show_vp:
        # ── 진짜 막대그래프형 매물대(Volume Profile) ──
        # 기존 shape/hrect 방식은 밴드처럼 보여서 사용자가 원하는 HTS식 막대그래프와 달랐습니다.
        # 여기서는 Plotly Bar(orientation='h')를 별도 숨김 x축(x99)에 올려 "실제 가로 막대그래프"로 표시합니다.
        vp_source = df.tail(min(len(df), 260)).copy()
        vp_df, poc = volume_profile(vp_source, bins=(30 if not mobile else 22))
        if not vp_df.empty:
            vp_df = vp_df.copy()
            vp_df["volume"] = vp_df["volume"].astype(float)
            vmax = float(vp_df["volume"].max()) + 1e-9
            total_v = float(vp_df["volume"].sum()) + 1e-9
            vp_df["mid"] = (vp_df["low"].astype(float) + vp_df["high"].astype(float)) / 2
            vp_df["bin_h"] = (vp_df["high"].astype(float) - vp_df["low"].astype(float)).abs()
            vp_df["ratio"] = vp_df["volume"] / vmax
            vp_df["pct"] = vp_df["volume"] / total_v * 100

            # 핵심 매물대만 선택: 너무 많으면 가격 차트가 지저분해짐
            top_n = 10 if not mobile else 6
            min_ratio = 0.16 if not mobile else 0.25
            top_idx = set(vp_df.sort_values("volume", ascending=False).head(top_n).index.tolist())
            vp_draw = vp_df[(vp_df.index.isin(top_idx)) | (vp_df["ratio"] >= min_ratio)].copy()
            vp_draw = vp_draw.sort_values("mid", ascending=True)

            # 가격 차트 왼쪽 2%~23% 영역에 별도 볼륨프로파일 x축 생성
            # xaxis99는 가격 x축과 독립된 0~100 상대 매물량 축입니다.
            fig.update_layout(
                xaxis99=dict(
                    domain=[0.010, 0.215 if not mobile else 0.175],
                    anchor="y",
                    range=[0, 112],
                    visible=False,
                    fixedrange=True,
                    showgrid=False,
                    zeroline=False,
                )
            )

            y_vals = vp_draw["mid"].tolist()
            x_vals = (vp_draw["ratio"] * 100).tolist()
            widths = (vp_draw["bin_h"] * 0.82).tolist()
            colors = []
            line_colors = []
            labels = []
            for _, rr in vp_draw.iterrows():
                mid = float(rr["mid"])
                is_poc = np.isfinite(poc) and abs(mid - float(poc)) <= max(float(rr["bin_h"]) * 0.80, 1e-9)
                ratio = float(rr["ratio"])
                if is_poc:
                    colors.append("rgba(210,145,42,0.86)")
                    line_colors.append("rgba(120,70,8,1.0)")
                    labels.append(f"POC {abbreviate_num(rr['volume'])}({rr['pct']:.1f}%)")
                elif ratio >= 0.55:
                    colors.append("rgba(226,186,118,0.78)")
                    line_colors.append("rgba(160,100,25,0.85)")
                    labels.append(f"{abbreviate_num(rr['volume'])}({rr['pct']:.1f}%)")
                else:
                    colors.append("rgba(232,203,151,0.58)")
                    line_colors.append("rgba(160,100,25,0.45)")
                    labels.append(f"{abbreviate_num(rr['volume'])}({rr['pct']:.1f}%)")

            fig.add_trace(go.Bar(
                x=x_vals,
                y=y_vals,
                width=widths,
                orientation="h",
                marker=dict(color=colors, line=dict(color=line_colors, width=0.8)),
                opacity=0.92,
                xaxis="x99",
                yaxis="y",
                showlegend=False,
                hovertemplate="<b>가격대별 매물대</b><br>가격: %{y:,.0f}<br>상대매물: %{x:.1f}%<extra></extra>",
                name="가격대별 매물대",
            ))

            # 막대 끝 라벨: 실제 bar trace 위에 text scatter로 표시
            label_x = [min(float(x) + 3.5, 108) for x in x_vals]
            fig.add_trace(go.Scatter(
                x=label_x,
                y=y_vals,
                mode="text",
                text=labels,
                textposition="middle left",
                textfont=dict(size=(8 if not mobile else 7), color="#f6d28b", family=FONT_MONO),
                xaxis="x99",
                yaxis="y",
                showlegend=False,
                hoverinfo="skip",
            ))

            # 제목도 작게: 매물대가 차트를 지배하지 않도록 함
            # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_036] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_036_MAIN_render_main_chart] 메인 매물대: 매물대 제목 박스 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(
                x=0.020, xref="paper", y=0.960, yref="paper",
                text="<b>매물대</b>",
                showarrow=False,
                xanchor="left",
                yanchor="top",
                font=dict(size=10, color="#f6d28b", family=FONT_MONO),
                bgcolor="rgba(30,22,10,0.72)",
                bordercolor="rgba(210,145,42,0.55)",
                borderwidth=1,
                borderpad=4,
            )

            # POC/VAH/VAL 기준선은 선과 우측 가격라벨만 남김
            try:
                vp_enh = volume_profile_enhanced(vp_source, bins=(40 if not mobile else 28))
                vah = float(vp_enh.get("vah", np.nan)) if vp_enh.get("available") else np.nan
                val = float(vp_enh.get("val", np.nan)) if vp_enh.get("available") else np.nan
                poc2 = float(vp_enh.get("poc", poc)) if vp_enh.get("available") else poc
                if np.isfinite(poc2):
                    poc = poc2
                if np.isfinite(vah) and np.isfinite(val) and vah > val:
                    fig.add_hline(y=vah, line_color="rgba(210,145,42,0.52)", line_width=1.0, line_dash="dash", row=1, col=1)
                    fig.add_hline(y=val, line_color="rgba(210,145,42,0.52)", line_width=1.0, line_dash="dash", row=1, col=1)
                    price_label_items.append({"y": vah, "text": f"VAH {vah:,.0f}", "color": "rgba(210,145,42,0.90)", "text_color": "#2b1a04", "bgcolor": "rgba(255,232,190,0.96)", "font_size": 8, "priority": 3})
                    price_label_items.append({"y": val, "text": f"VAL {val:,.0f}", "color": "rgba(210,145,42,0.90)", "text_color": "#2b1a04", "bgcolor": "rgba(255,232,190,0.96)", "font_size": 8, "priority": 3})
            except Exception:
                pass

            if np.isfinite(poc):
                fig.add_hline(y=poc, line_color="rgba(210,145,42,0.95)", line_width=1.8, line_dash="solid", row=1, col=1)
                price_label_items.append({
                    "y": poc,
                    "text": f"POC {poc:,.0f}",
                    "color": "rgba(210,145,42,0.95)",
                    "text_color": "#2b1a04",
                    "bgcolor": "rgba(255,209,102,0.98)",
                    "font_size": 9,
                    "priority": 1,
                })
    if show_sr:
        sr_raw = support_resistance(ind["close"], n=5, tol=0.018)
        sr_lvls = pick_sr_levels(sr_raw, cp, max_levels=6, min_gap_ratio=0.006)
        for typ, price, _ in sr_lvls:
            line_color = "rgba(255,77,109,0.32)" if typ == "S" else "rgba(77,171,247,0.32)"
            label_bg = "rgba(0,150,118,0.96)" if typ == "S" else "rgba(205,45,75,0.96)"
            fig.add_hline(y=price, line_color=line_color, line_width=1.15, line_dash="dot", row=1, col=1)
            price_label_items.append({"y": price, "text": f"{'지지' if typ == 'S' else '저항'} {price:,.0f}", "color": P["up"] if typ == "S" else P["dn"], "text_color": "#ffffff", "bgcolor": label_bg, "font_size": 9, "priority": 1})
    if show_pivot:
        pv = pivot_points(df)
        pv_cols = {"PP": P["warn"], "R1": "#f87171", "R2": "#ef4444", "S1": P["up"], "S2": "#10b981"}
        pv_lab = {"PP": "중심", "R1": "저항1", "R2": "저항2", "S1": "지지1", "S2": "지지2"}
        for key, val in pv.items():
            is_r = key.startswith("R"); is_s = key.startswith("S")
            pv_bg = "rgba(205,45,75,0.92)" if is_r else ("rgba(0,150,118,0.92)" if is_s else "rgba(255,209,102,0.95)")
            pv_txt = "#ffffff" if (is_r or is_s) else "#1a1a1a"
            fig.add_hline(y=val, line_color=pv_cols.get(key, P["txt2"]), line_width=1.0, line_dash="longdash", row=1, col=1)
            price_label_items.append({"y": val, "text": f"{pv_lab.get(key, key)} {val:,.0f}", "color": pv_cols.get(key, P["txt2"]), "text_color": pv_txt, "bgcolor": pv_bg, "font_size": 8, "priority": 3})
    price_label_items.append({"y": cp, "text": f"현재가 {cp:,.0f}", "color": P["accent"], "text_color": "#06121f", "bgcolor": "rgba(99,179,237,0.98)", "font_size": 10, "border_width": 1.4, "priority": 0})
    fig = add_current_position_marker(fig, df.index[-1], cp, row=1, col=1, label="현재가", price_fmt=",.0f", opinion=build_current_position_opinion(df, ind, panel="price", value=cp))
    if show_price_labels:
        y_min, y_max = float(df["Low"].min()), float(df["High"].max())
        pad = max((y_max - y_min) * 0.05, cp * 0.01)
        if mobile: price_label_items = [it for it in price_label_items if it.get("priority", 5) <= 2]
        add_price_labels(fig, price_label_items, y_min=y_min - pad, y_max=y_max + pad, row=1, x_pos=1.0)

    # 전문가형 분석 표식: 추세선·스윙·지지저항존·거래량 폭발·이벤트 콜아웃
    fig = add_expert_technical_overlays(fig, df, ind, main_fib=main_fib, touch_map=touch_map, mobile=mobile, show_sr_overlay=show_sr)
    
    # ── SuperTrend Overlay ──
    if show_supertrend and "supertrend" in ind:
        atr = float(ind["atr"].iloc[-1]) if "atr" in ind else cp * 0.02
        st_vals = ind["supertrend"]
        st_dirs = ind["trend_dir"]
        
        st_up = st_vals.copy()
        st_dn = st_vals.copy()
        st_up[st_dirs == -1] = np.nan
        st_dn[st_dirs == 1] = np.nan
        
        # Plot Upward SuperTrend (Green)
        fig.add_trace(go.Scatter(
            x=df.index, y=st_up, mode="lines", name="SuperTrend Up",
            line=dict(color="#00d4a8", width=2.2, dash="solid"), showlegend=False
        ), row=1, col=1)
        
        # Plot Downward SuperTrend (Red)
        fig.add_trace(go.Scatter(
            x=df.index, y=st_dn, mode="lines", name="SuperTrend Down",
            line=dict(color="#ff4d6d", width=2.2, dash="solid"), showlegend=False
        ), row=1, col=1)
        
        # SuperTrend flip signals
        for i in range(1, len(st_dirs)):
            if st_dirs.iloc[i-1] == -1 and st_dirs.iloc[i] == 1:
                fig.add_trace(go.Scatter(
                    x=[df.index[i]], y=[df["Low"].iloc[i] - atr * 0.45], mode="markers",
                    marker=dict(symbol="triangle-up", size=11, color="#00d4a8", line=dict(color="#fff", width=1.1)),
                    text=["ST Buy"], textposition="bottom center",
                    textfont=dict(color="#00d4a8", size=9, family=FONT_MONO),
                    showlegend=False, hoverinfo="skip"
                ), row=1, col=1)
            elif st_dirs.iloc[i-1] == 1 and st_dirs.iloc[i] == -1:
                fig.add_trace(go.Scatter(
                    x=[df.index[i]], y=[df["High"].iloc[i] + atr * 0.45], mode="markers",
                    marker=dict(symbol="triangle-down", size=11, color="#ff4d6d", line=dict(color="#fff", width=1.1)),
                    text=["ST Sell"], textposition="top center",
                    textfont=dict(color="#ff4d6d", size=9, family=FONT_MONO),
                    showlegend=False, hoverinfo="skip"
                ), row=1, col=1)

    vcolors = ["rgba(255,77,109,0.55)" if c >= o else "rgba(77,171,247,0.55)" for o, c in zip(df["Open"], df["Close"])]
    fig.add_trace(go.Bar(x=df.index, y=df["Volume"], name="거래량", marker_color=vcolors, showlegend=False), row=2, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=ind["vol20"], mode="lines", name="Vol20", line=dict(color=P["warn"], width=1.3, dash="dot"), showlegend=False), row=2, col=1)
    fig = add_series_current_marker(fig, df, df["Volume"], row=2, label="현재 거래량", panel="volume", ind=ind, color=P["warn"], price_fmt=",.0f")
    has_inv = float(ind["foreign_net"].abs().sum() + ind["institution_net"].abs().sum() + ind["individual_net"].abs().sum()) > 0
    if has_inv:
        # 1. 일별 순매매 (막대 그래프) - Primary Y-Axis (연한 반투명 파스텔톤으로 설정하여 배경 처리)
        fig.add_trace(go.Bar(x=df.index, y=ind["foreign_net"], name="외국인 일별", marker_color="rgba(59,130,246,0.32)", showlegend=False), row=3, col=1, secondary_y=False)
        fig.add_trace(go.Bar(x=df.index, y=ind["institution_net"], name="기관 일별", marker_color="rgba(16,185,129,0.32)", showlegend=False), row=3, col=1, secondary_y=False)
        fig.add_trace(go.Bar(x=df.index, y=ind["individual_net"], name="개인 일별", marker_color="rgba(249,115,22,0.32)", showlegend=False), row=3, col=1, secondary_y=False)
        
        # 2. 누적 순매수 (꺾은선 그래프) - Secondary Y-Axis (장기 매집 추세를 한눈에 선명하게 파악)
        f_cum = ind["foreign_net"].cumsum()
        i_cum = ind["institution_net"].cumsum()
        p_cum = ind["individual_net"].cumsum()
        smart_cum = (ind['foreign_net'] + ind['institution_net']).cumsum()
        
        fig.add_trace(go.Scatter(x=df.index, y=f_cum, mode='lines', name="외국인 누적", line=dict(color='#3b82f6', width=1.8), showlegend=False), row=3, col=1, secondary_y=True)
        fig.add_trace(go.Scatter(x=df.index, y=i_cum, mode='lines', name="기관 누적", line=dict(color='#10b981', width=1.8), showlegend=False), row=3, col=1, secondary_y=True)
        fig.add_trace(go.Scatter(x=df.index, y=p_cum, mode='lines', name="개인 누적", line=dict(color='#f97316', width=1.8), showlegend=False), row=3, col=1, secondary_y=True)
        fig.add_trace(go.Scatter(x=df.index, y=smart_cum, mode='lines', name="스마트머니 누적", line=dict(color='#ffd166', width=2.8), showlegend=False), row=3, col=1, secondary_y=True)
        fig = add_series_current_marker(fig, df, smart_cum, row=3, label="현재 스마트머니", panel="volume", ind=ind, color="#ffd166", price_fmt=",.0f", secondary_y=True, yref="y4")
    else:
        # 수급 데이터가 없는 해외/일부 종목도 3번 패널의 현재 위치가 비어 보이지 않도록 기준선을 명시합니다.
        zero_flow = pd.Series(0.0, index=df.index)
        fig.add_trace(go.Scatter(x=df.index, y=zero_flow, mode="lines", line=dict(color="rgba(255,255,255,0.16)", width=1, dash="dot"), showlegend=False, hovertemplate="수급 데이터 없음<extra></extra>"), row=3, col=1, secondary_y=False)
        fig = add_series_current_marker(fig, df, zero_flow, row=3, label="수급 기준선", panel="volume", ind=ind, color="#94a3b8", price_fmt=",.0f")
    hc = ["rgba(255,77,109,0.70)" if v >= 0 else "rgba(77,171,247,0.70)" for v in ind["hist"]]
    fig.add_trace(go.Bar(x=df.index, y=ind["hist"], name="Hist", marker_color=hc, showlegend=False), row=4, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=ind["macd"], mode="lines", name="MACD", line=dict(color="#22d3ee", width=1.8), showlegend=False), row=4, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=ind["signal"], mode="lines", name="Signal", line=dict(color="#fb923c", width=1.8), showlegend=False), row=4, col=1)
    fig = add_series_current_marker(fig, df, ind["macd"], row=4, label="현재 MACD", panel="macd", ind=ind, color="#22d3ee", price_fmt=",.2f", yref="y5")
    fig.add_hline(y=0, line_color="rgba(255,255,255,0.12)", line_width=1, row=4, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=ind["rsi"], mode="lines", name="RSI", line=dict(color="#e879f9", width=2), showlegend=False, hovertemplate="RSI %{y:.1f}<extra></extra>"), row=5, col=1)
    if "mfi" in ind:
        fig.add_trace(go.Scatter(x=df.index, y=ind["mfi"], mode="lines", name="MFI", line=dict(color="#34d399", width=1.25, dash="dot"), showlegend=False, hovertemplate="MFI %{y:.1f}<extra></extra>"), row=5, col=1)
    if "stoch_k" in ind and "stoch_d" in ind:
        fig.add_trace(go.Scatter(x=df.index, y=ind["stoch_k"], mode="lines", name="StochRSI %K", line=dict(color="#facc15", width=1.05), showlegend=False, hovertemplate="StochRSI K %{y:.1f}<extra></extra>"), row=5, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=ind["stoch_d"], mode="lines", name="StochRSI %D", line=dict(color="#fb923c", width=1.05, dash="dash"), showlegend=False, hovertemplate="StochRSI D %{y:.1f}<extra></extra>"), row=5, col=1)
    fig = add_series_current_marker(fig, df, ind["rsi"], row=5, label="현재 RSI", panel="rsi", ind=ind, color="#e879f9", price_fmt=",.1f", yref="y6")
    for lv, col in [(70, "rgba(255,77,109,0.35)"), (50, "rgba(255,255,255,0.14)"), (30, "rgba(0,212,168,0.35)")]:
        fig.add_hline(y=lv, line_color=col, line_width=1, line_dash="dash", row=5, col=1)

    # ── Squeeze Momentum Oscillator ──
    if show_squeeze and "sqz_val" in ind:
        sqz_val = ind["sqz_val"]
        sqz_on = ind["sqz_on"]
        
        sqz_colors = []
        for i in range(len(sqz_val)):
            val = sqz_val.iloc[i]
            if np.isnan(val):
                sqz_colors.append("rgba(0,0,0,0)")
                continue
            prev_val = sqz_val.iloc[i-1] if i > 0 else 0.0
            if val >= 0:
                if val > prev_val:
                    sqz_colors.append(P["up"])  # 상승색 (한국식: 빨강)
                else:
                    sqz_colors.append("rgba(0,120,95,0.85)") # dark green
            else:
                if val < prev_val:
                    sqz_colors.append(P["dn"])  # 하락색 (한국식: 파랑)
                else:
                    sqz_colors.append("rgba(160,25,45,0.85)") # dark red
                    
        fig.add_trace(go.Bar(
            x=df.index, y=sqz_val, name="스퀴즈 모멘텀",
            marker_color=sqz_colors, showlegend=False
        ), row=6, col=1)
        
        fig.add_hline(y=0, line_color="rgba(255,255,255,0.15)", line_width=1, row=6, col=1)
        
        dot_colors = ["#ff4d6d" if on else "#00d4a8" for on in sqz_on]
        fig.add_trace(go.Scatter(
            x=df.index, y=pd.Series(0.0, index=df.index), mode="markers",
            marker=dict(color=dot_colors, size=6), showlegend=False, name="스퀴즈 상태"
        ), row=6, col=1)
        fig = add_series_current_marker(fig, df, sqz_val, row=6, label="현재 스퀴즈", panel="squeeze", ind=ind, color="#00d4a8", price_fmt=",.2f", yref="y7")

    # 하단 보조지표 패널별 전문가형 분석 표식
    fig = add_expert_indicator_overlays(fig, df, ind, mobile=mobile)

    # 단일 이벤트가 아닌 복합 조건 기반의 강력 매수/긴급 매도 사인만 상시 강조
    fig = add_elite_confluence_action_signals(fig, df, ind, mobile=mobile)

    # 일반 도움말은 hover 표식으로 정리하고, 강력 매수/긴급 매도만 상시 표시
    _callout_x_end = route_callouts_to_right_blank_space(fig, df, ind, mobile=mobile)

    decision = build_chart_action_cockpit(df, ind, main_fib=main_fib)
    fig = add_action_cockpit_annotation(fig, decision, x=(0.995 if not mobile else 0.985), y=0.985)

    _h = 1450 if mobile else (1980 if show_squeeze else 1820)
    # 우측 가격/지지/저항/매물대 라벨이 보일 수 있도록 메인차트 오른쪽 rail 확보
    _main_right_margin = (120 if mobile else 260) if show_price_labels else (18 if mobile else MAIN_TUNE['MARGIN_RIGHT'])
    _margin = dict(l=34, r=_main_right_margin, t=86, b=58) if mobile else dict(l=45, r=_main_right_margin, t=115, b=70)
    _title_size = 14 if mobile else 18
    fig.update_layout(template="plotly_dark", height=_h, paper_bgcolor=P["bg_base"], plot_bgcolor=P["bg_panel"], font=dict(color=P["txt"], family=FONT_MONO, size=(MAIN_TUNE['FONT_SIZE_MOBILE'] if mobile else MAIN_TUNE['FONT_SIZE_PC'])), margin=_margin, title=None, xaxis_rangeslider_visible=False, showlegend=False, barmode="overlay", bargap=0.05, dragmode=(False if mobile else "zoom"))
    fig.update_xaxes(range=[df.index[0], main_x_end])
    num_rows = 6 if show_squeeze else 5
    for r in range(1, num_rows + 1):
        fig.update_xaxes(row=r, col=1, showgrid=False, showticklabels=True, tickformatstops=HTS_TICKFORMATSTOPS, nticks=30, tickangle=-45, automargin=True, tickfont=dict(color=P["txt2"], size=10, family=FONT_MONO))
        fig.update_yaxes(row=r, col=1, gridcolor="rgba(255,255,255,0.07)", tickfont=dict(color=P["txt2"], size=11, family=FONT_MONO))
    fig.update_yaxes(title_text="거래량", row=2, col=1)
    fig.update_yaxes(title_text="수급", row=3, col=1)
    fig.update_yaxes(title_text="누적수급", row=3, col=1, secondary_y=True)
    fig.update_yaxes(title_text="MACD", row=4, col=1)
    fig.update_yaxes(title_text="RSI", range=[0, 100], row=5, col=1)
    if show_squeeze:
        fig.update_yaxes(title_text="스퀴즈", row=6, col=1)

    period_text = f"{df.index[0].strftime('%Y-%m-%d')} ~ {df.index[-1].strftime('%Y-%m-%d')}"
    top_banner_items = [("캔들", P["accent"]), ("MA20", P["ma20"]), ("EMA200", "#a78bfa")]
    if show_ichimoku:
        top_banner_items += [("일목 전환/기준", "#fb923c"), ("선행구름", "#00e676")]
    if show_zlema:
        top_banner_items.append(("ZLEMA/T3", "#00e5ff"))
    if show_avwap:
        top_banner_items.append(("AVWAP", "#f472b6"))
    if show_cpr or show_chandelier:
        top_banner_items.append(("CPR/ATR스탑", "#ffd166"))
    add_row_banner(fig, "yaxis", "① 가격·추세·핵심 레벨", top_banner_items, period_text, font_size=PATTERN_TUNE['BANNER_FONT_SIZE'])
    add_row_banner(fig, "yaxis2", "② 거래량", [("Volume", P["accent"]), ("Vol20", P["warn"])], "거래량/평균 거래량")
    add_row_banner(fig, "yaxis3", "③ 투자자 수급", [("외인일별/누적", "#3b82f6"), ("기관일별/누적", "#10b981"), ("개인일별/누적", "#f97316"), ("스마트머니 누적", "#ffd166")], "막대: 일별 순매매 (좌) / 선: 누적 수급 (우)")
    add_row_banner(fig, "yaxis5", "④ MACD 모멘텀", [("MACD", "#22d3ee"), ("Signal", "#fb923c"), ("Histogram", P["up"])], "추세 전환/가속")
    add_row_banner(fig, "yaxis6", "⑤ RSI·MFI·StochRSI", [("RSI", "#e879f9"), ("MFI", "#34d399"), ("StochRSI", "#facc15"), ("70/80 과열", P["dn"]), ("30/20 과매도", P["up"])], "모멘텀/자금흐름 동조")
    if show_squeeze:
        add_row_banner(fig, "yaxis7", "⑥ 스퀴즈 모멘텀", [("모멘텀", "#00d4a8"), ("스퀴즈 ON", "#ff4d6d"), ("스퀴즈 OFF", "#00d4a8")], "상승/하락 가속도")
    fig = apply_smart_annotation_layout(fig, df, mobile=mobile, reserve_right_rail=True, chart_name="main")
    fig = cleanup_old_chart_annotations(fig, df, recent_bars=45)
    fig = add_figure_banner(fig, title + " 🦅(엘리트 트레이딩 뷰)", [("가격", P['accent']), ("거래량", P['warn']), ("수급", '#ffd166'), ("MACD/RSI", '#22d3ee')], note='가격·수급·모멘텀 입체 확인', mobile=mobile, y=1.02)
    return fig

def render_fibonacci_chart(df, ind, main_fib, recent_fib, level_table, confluence, touch_map, title, mobile=False):
    # [피보차트-튜닝] 피보나치 차트 전용 튜닝 함수
    # 초보자 안내: 피보나치 지지/저항 전용 차트입니다.
    # - title: 차트 제목
    # - level_table: 피보 레벨 표 데이터
    # - confluence: 레벨이 겹치는 강한 구간 정보
    # - hline / hrect 부분은 피보 선과 영역 색상을 정하는 코드입니다.
    price = float(ind["close"].iloc[-1])
    direction = str(main_fib["swing"].get("direction", "up"))
    tpl = select_fibonacci_template(main_fib)
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=(0.080 if not mobile else 0.068), row_heights=[0.66, 0.15, 0.19])
    fig.add_trace(go.Candlestick(x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"], increasing_line_color=P["up"], decreasing_line_color=P["dn"], increasing_fillcolor="rgba(255,77,109,0.72)", decreasing_fillcolor="rgba(77,171,247,0.82)", showlegend=False, name="가격"), row=1, col=1)
    fig = add_current_position_marker(fig, df.index[-1], price, row=1, col=1, label="피보 현재가", price_fmt=",.0f", opinion=build_current_position_opinion(df, ind, panel="price", value=price))
    for nm, series, color, width, dash in [("MA20", ind["ma20"], "#ffcc33", 1.8, "solid"), ("MA60", ind["ma60"], "#00bcd4", 1.5, "solid"), ("MA120", ind["ma120"], "#ff4d4f", 1.5, "solid"), ("VWAP", ind["vwap"], "#111111", 1.25, "solid")]:
        fig.add_trace(go.Scatter(x=df.index, y=series, mode="lines", name=nm, line=dict(color=color, width=width, dash=dash), showlegend=False), row=1, col=1)
    main_levels = main_fib["levels"]
    band_colors = {(0.786, 1.0): "rgba(244,67,54,0.18)", (0.618, 0.786): "rgba(33,150,243,0.16)", (0.5, 0.618): "rgba(76,175,80,0.16)", (0.382, 0.5): "rgba(139,195,74,0.16)", (0.236, 0.382): "rgba(255,193,7,0.16)", (0.0, 0.236): "rgba(63,81,181,0.16)"}
    for (a, b), color in band_colors.items():
        y0 = min(main_levels[a], main_levels[b])
        y1 = max(main_levels[a], main_levels[b])
        fig.add_hrect(y0=y0, y1=y1, fillcolor=color, line_width=0, row=1, col=1)
    label_items = []
    fib_line_colors = {0.0: "#5067c5", 0.236: "#f44336", 0.382: "#4caf50", 0.5: "#2e7d32", 0.618: "#00a6a6", 0.786: "#42a5f5", 1.0: "#5e6b84"}
    for ratio, level in sorted(main_levels.items(), key=lambda x: x[1]):
        width = 2.6 if ratio in [0.382, 0.5, 0.618] else 1.6
        line_col = fib_line_colors.get(ratio, P["fib_main"])
        fig.add_hline(y=level, line_color=line_col, line_width=width, line_dash="solid", row=1, col=1)
        row_info = level_table[level_table["비율"] == f"{ratio:.3f}"]
        touches = int(row_info.iloc[0]["반응 횟수"]) if not row_info.empty else 0
        label_items.append({"y": level, "text": f"Fib {ratio:.3f} · {fmt_price(level)} · {touches}회", "color": line_col, "text_color": "#ffffff", "bgcolor": "rgba(10,40,130,0.97)" if ratio <= 1.0 else "rgba(160,20,45,0.97)", "font_size": 10 if ratio in [0.382, 0.5, 0.618] else 9, "border_width": 1.3, "priority": 1 if ratio in [0.382, 0.5, 0.618] else 3})
    for ratio, lv in main_fib["ext_up"].items():
        fig.add_hline(y=lv, line_color="rgba(255,99,132,0.55)", line_width=1.25, line_dash="longdash", row=1, col=1)
        label_items.append({"y": lv, "text": f"확장 {ratio:.3f} · {fmt_price(lv)}", "color": P["dn"], "text_color": "#ffffff", "bgcolor": "rgba(180,20,45,0.97)", "font_size": 9, "border_width": 1.2, "priority": 4})
    for ratio, lv in main_fib["ext_dn"].items():
        fig.add_hline(y=lv, line_color="rgba(120,120,120,0.45)", line_width=1.0, line_dash="longdash", row=1, col=1)
    if recent_fib:
        for ratio, level in sorted(recent_fib["levels"].items(), key=lambda x: x[1]):
            fig.add_hline(y=level, line_color="rgba(70,70,70,0.45)", line_width=0.9, line_dash="dash", row=1, col=1)
    for ratio in [0.382, 0.5, 0.618]:
        level = main_levels[ratio]
        touches = touch_map.get(ratio, [])
        if touches:
            xs = touches[-8:]
            ys = [level] * len(xs)
            fig.add_trace(go.Scatter(x=xs, y=ys, mode="markers", showlegend=False, marker=dict(size=18, color="rgba(255,224,130,0.55)", line=dict(color="rgba(0,0,0,0.92)", width=2.2))), row=1, col=1)
    for c in confluence:
        fig.add_hrect(y0=c["price"] * 0.996, y1=c["price"] * 1.004, fillcolor="rgba(255,213,79,0.12)", line_width=0, row=1, col=1)

    # 전문가형 현재 위치 판독: 현재가와 황금비 구간을 차트 위에 직접 표시
    fig.add_hline(y=price, line_color="#111111", line_width=2.2, line_dash="dot", row=1, col=1)
    current_ratio = (price - main_fib["low"]) / (main_fib["range"] + 1e-9)
    if current_ratio >= 0.786:
        loc_msg, loc_col = "상단 고비율 · 추격 주의", "#f44336"
    elif current_ratio >= 0.618:
        loc_msg, loc_col = "황금비 상단 유지 · 추세 우위", "#00a6a6"
    elif current_ratio >= 0.382:
        loc_msg, loc_col = "중립 균형권 · 방향 확인", "#4caf50"
    else:
        loc_msg, loc_col = "하단 지지 테스트", "#f59e0b"
    # v24.1 right-edge fix:
    # 기존에는 현재가 말풍선을 미래 날짜(_fib_callout_x)에 놓고 x축 끝도 _fib_x_end까지
    # 13~18% 확장했습니다. 이 때문에 피보나치 차트 오른쪽에 실제 데이터가 없는 빈 날짜 영역이 생겼습니다.
    # 말풍선을 최신 봉 안쪽으로 당겨 배치하고, x축은 실제 마지막 봉에서 끝나게 합니다.
    # [CHART_TITLE_SEARCH: 피보나치 핵심 반응 요약 / Fibonacci Master] 아래 [BOXPOS_037] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
    # [BOXPOS_037_FIB_render_fibonacci_chart] 피보나치: 현재가·황금비 위치 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
    fig.add_annotation(x=df.index[-1], y=price, xref="x", yref="y",
                       text=f"<b>현재가 {price:,.0f}</b><br>{loc_msg}<br>스윙 위치 {current_ratio*100:.1f}%",
                       showarrow=True, arrowhead=2, ax=(-118 if not mobile else -86), ay=0,
                       xanchor="right", yanchor="middle",
                       font=dict(size=11, color=loc_col, family=FONT_MONO),
                       bgcolor="rgba(255,255,255,0.92)", bordercolor=loc_col, borderwidth=1.5)
    y_min = min(float(df["Low"].min()), min(main_fib["ext_dn"].values()))
    y_max = max(float(df["High"].max()), max(main_fib["ext_up"].values()))
    add_price_labels(fig, label_items, y_min=y_min, y_max=y_max, row=1, x_pos=1.0)
    vcolors = ["rgba(47,128,255,0.78)" if c >= o else "rgba(224,86,63,0.78)" for o, c in zip(df["Open"], df["Close"])]
    fig.add_trace(go.Bar(x=df.index, y=df["Volume"], name="거래량", marker_color=vcolors, showlegend=False), row=2, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=ind["vol20"], mode="lines", name="Vol20", line=dict(color="#111111", width=1.4), showlegend=False), row=2, col=1)
    fig = add_series_current_marker(fig, df, df["Volume"], row=2, label="피보 현재 거래량", panel="volume", ind=ind, color="#2f80ff", price_fmt=",.0f")
    fig.add_trace(go.Scatter(x=df.index, y=ind["rsi"], mode="lines", name="RSI", line=dict(color="#111111", width=2.0), showlegend=False), row=3, col=1)
    fig = add_series_current_marker(fig, df, ind["rsi"], row=3, label="피보 현재 RSI", panel="rsi", ind=ind, color="#111111", price_fmt=",.1f")
    for lv, col in [(70, "rgba(255,77,109,0.35)"), (50, "rgba(0,0,0,0.25)"), (30, "rgba(0,212,168,0.35)")]:
        fig.add_hline(y=lv, line_color=col, line_width=1, line_dash="dash", row=3, col=1)
    # 피보나치 차트 전체 스타일
    # - 흰 배경 테마를 쓰므로 배경색은 white 계열입니다.
    _fib_right_margin = 135 if mobile else 230
    fig.update_layout(template="plotly_white", height=(1040 if mobile else 1440), paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        margin=(dict(l=10, r=_fib_right_margin, t=82, b=45) if mobile else dict(l=15, r=_fib_right_margin, t=105, b=55)),
        title=None, font=dict(color="#111111", family=FONT_MONO, size=(FIB_TUNE['FONT_SIZE_MOBILE'] if mobile else FIB_TUNE['FONT_SIZE_PC'])),
        xaxis_rangeslider_visible=False, showlegend=False)
    fig.update_xaxes(range=[df.index[0], (pd.Timestamp(df.index[-1]) + pd.DateOffset(months=1))])
    for r in [1, 2, 3]:
        fig.update_xaxes(row=r, col=1, showgrid=True, showticklabels=True, tickformatstops=HTS_TICKFORMATSTOPS, nticks=30, tickangle=-45, automargin=True, gridcolor="rgba(0,0,0,0.06)", tickfont=dict(color="#111111", size=10, family=FONT_MONO))
        fig.update_yaxes(row=r, col=1, showgrid=True, gridcolor="rgba(0,0,0,0.08)")
    fig.update_yaxes(title_text="Price", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    fig.update_yaxes(title_text="RSI/MACD", range=[0, 100], row=3, col=1)

    period_text = f"{df.index[0].strftime('%Y-%m-%d')} ~ {df.index[-1].strftime('%Y-%m-%d')}"
    add_row_banner(fig, "yaxis", "① Fibonacci 가격 레벨", [("Fib 0.382", "#4caf50"), ("Fib 0.500", "#2e7d32"), ("Fib 0.618", "#00a6a6"), ("확장 목표", P["dn"])], period_text, font_size=FIB_TUNE["BANNER_FONT_SIZE"])
    add_row_banner(fig, "yaxis2", "② 거래량", [("Volume", "#2f80ff"), ("Vol20", "#111111")], "거래량/평균 거래량")
    add_row_banner(fig, "yaxis3", "③ RSI", [("RSI", "#111111"), ("70 과열", P["dn"]), ("30 과매도", P["up"])], "피보 레벨 반응 확인")
    fig = apply_smart_annotation_layout(fig, df, mobile=mobile, reserve_right_rail=True, chart_name="fibonacci")
    fig = cleanup_old_chart_annotations(fig, df, recent_bars=45)
    fig = add_figure_banner(fig, title + " 🦅(엘리트 트레이딩 뷰)", [("가격", P['accent']), ("거래량", P['warn']), ("수급", '#ffd166'), ("MACD/RSI", '#22d3ee')], note='가격·수급·모멘텀 입체 확인', mobile=mobile, y=1.01)
    return fig



def render_elite_technique_charts(df: pd.DataFrame, ind: Dict, display_name: str, unit: str, mobile: bool = False):
    # [엘리트차트-튜닝] 엘리트 종합지표 차트 전용 튜닝 함수
    # 초보자 안내: 엘리트 마스터 전용 종합 지표 차트입니다.
    # - 이 차트는 일목, DMI/ADX, CCI/BI, MACD/RSI를 한 번에 보여줍니다.
    # - 현재 가장 레이아웃이 잘 정리된 기준 차트로 사용 중입니다.
    # - 다른 차트 디자인을 맞출 때 이 함수의 height, margin, banner 스타일을 참고하면 됩니다.
    """사용자가 제공한 엘리트 기술분석 전용 차트 묶음.

    기존 메인차트에 없던 DMI/ADX, CCI+BI, 일목 전환선/기준선/구름,
    볼린저 스퀴즈/반대선 패턴을 한 화면에 추가로 시각화합니다.
    """
    sub = df.tail(min(len(df), 220)).copy()
    if len(sub) < 40:
        return None

    close = ind["close"].reindex(sub.index).astype(float)
    high = sub["High"].astype(float)
    low = sub["Low"].astype(float)
    open_ = sub["Open"].astype(float)
    vol = sub["Volume"].astype(float).fillna(0)
    vr = ind["vol_ratio"].reindex(sub.index).replace([np.inf, -np.inf], np.nan).fillna(0).astype(float)
    macd = ind["macd"].reindex(sub.index).astype(float)
    sig = ind["signal"].reindex(sub.index).astype(float)
    rsi = ind["rsi"].reindex(sub.index).astype(float)
    plus_di = ind["plus_di"].reindex(sub.index).astype(float)
    minus_di = ind["minus_di"].reindex(sub.index).astype(float)
    adx = ind["adx"].reindex(sub.index).astype(float)
    bb_upper = ind["bb_upper"].reindex(sub.index).astype(float)
    bb_lower = ind["bb_lower"].reindex(sub.index).astype(float)
    bb_mid = ind["bb_mid"].reindex(sub.index).astype(float)
    bb_width = ind["bb_width"].reindex(sub.index).astype(float)

    # Ichimoku 핵심선 (미래 26일 확장 리샘플링 적용)
    conv = (high.rolling(9, min_periods=5).max() + low.rolling(9, min_periods=5).min()) / 2
    base = (high.rolling(26, min_periods=10).max() + low.rolling(26, min_periods=10).min()) / 2
    span1_raw = (conv + base) / 2
    span2_raw = (high.rolling(52, min_periods=20).max() + low.rolling(52, min_periods=20).min()) / 2
    
    last_dt = df.index[-1]
    # timeframe 판단용 헬퍼 변수 추출 (없을 경우 st.session_state 및 df 인덱스 간격으로 자동 추적)
    tf_val = "일봉"
    try:
        import streamlit as st
        tf_val = st.session_state.get("timeframe", "일봉")
    except Exception:
        pass
    
    if "분봉" in tf_val:
        min_step = 15
        if "5m" in tf_val: min_step = 5
        elif "30m" in tf_val: min_step = 30
        elif "1h" in tf_val: min_step = 60

# [CHART_TITLE_SEARCH_FUNC] 차트제목검색: 🎓 엘리트 마스터 전용 종합 지표 차트 / 엘리트 기술분석 전용 차트
# [POSFUNC_ELITE_CHART] 엘리트 종합지표 차트 풍선 위치: render_elite_technique_charts() 안의 BOXPOS_ELITE_* 및 ax_val/ay_val을 조정하세요.
        future_dates = [last_dt + pd.Timedelta(minutes=min_step * i) for i in range(1, 27)]
    else:
        day_step = 1
        if tf_val == "주봉": day_step = 7
        elif tf_val == "월봉": day_step = 30
        elif tf_val == "년봉": day_step = 365
        future_dates = [last_dt + pd.Timedelta(days=day_step * i) for i in range(1, 27)]
        
    extended_index = sub.index.append(pd.Index(future_dates))
    
    span1 = pd.Series(index=extended_index, dtype=float)
    span2 = pd.Series(index=extended_index, dtype=float)
    
    span1.iloc[26:] = span1_raw.values
    span2.iloc[26:] = span2_raw.values

    # CCI + BI
    tp = (high + low + close) / 3
    sma_tp = tp.rolling(20, min_periods=10).mean()
    mad = (tp - sma_tp).abs().rolling(20, min_periods=10).mean()
    cci = (tp - sma_tp) / (0.015 * (mad + 1e-9))
    bi = (((close - low) - (high - close)) / ((high - low) + 1e-9) * vol).rolling(10, min_periods=3).sum()
    bi_norm = bi / (bi.abs().rolling(60, min_periods=10).max() + 1e-9) * 100

    fig = make_subplots(
        rows=4, cols=1, shared_xaxes=True, vertical_spacing=(0.075 if not mobile else 0.06),
        row_heights=[0.46, 0.18, 0.18, 0.18],
        specs=[[{}], [{}], [{"secondary_y": True}], [{}]]
    )

    fig.add_trace(go.Candlestick(
        x=sub.index, open=sub["Open"], high=sub["High"], low=sub["Low"], close=sub["Close"],
        increasing_line_color=P["up"], decreasing_line_color=P["dn"],
        increasing_fillcolor="rgba(255,77,109,0.76)", decreasing_fillcolor="rgba(77,171,247,0.80)",
        showlegend=False, name="가격"), row=1, col=1)
    fig = add_current_position_marker(fig, sub.index[-1], float(close.iloc[-1]), row=1, col=1, label="엘리트 현재가", price_fmt=",.0f", opinion=build_current_position_opinion(sub, ind, panel="ichimoku", value=float(close.iloc[-1])))

    # Bollinger + Ichimoku
    fig.add_trace(go.Scatter(x=sub.index, y=bb_upper, mode="lines", line=dict(color=P["accent"], width=1.3, dash="dot"), name="BB 상단", showlegend=False), row=1, col=1)
    fig.add_trace(go.Scatter(x=sub.index, y=bb_lower, mode="lines", line=dict(color="rgba(34,211,238,0.80)", width=1.3, dash="dot"), name="BB 하단", showlegend=False), row=1, col=1)
    fig.add_trace(go.Scatter(x=sub.index, y=bb_mid, mode="lines", line=dict(color="rgba(255,209,102,0.65)", width=1.1), name="BB 중심", showlegend=False), row=1, col=1)
    # ── [HTS 최적화] 일목균형표 전환선, 기준선, 구름대 및 후행스팬 오버레이 ──
    fig.add_trace(go.Scatter(x=sub.index, y=conv, mode="lines", line=dict(color="#fb923c", width=2.0), name="일목 전환선 (9)", showlegend=False, legendrank=54), row=1, col=1)
    fig.add_trace(go.Scatter(x=sub.index, y=base, mode="lines", line=dict(color="#6366f1", width=2.0), name="일목 기준선 (26)", showlegend=False, legendrank=53), row=1, col=1)
    fig.add_trace(go.Scatter(x=extended_index, y=span1, mode="lines", line=dict(color="#00e676", width=2.0), name="선행스팬1 (양운경계)", showlegend=False, legendrank=52), row=1, col=1)
    fig.add_trace(go.Scatter(x=extended_index, y=span2, mode="lines", line=dict(color="#ff1744", width=2.0), fill="tonexty", fillcolor="rgba(255, 190, 100, 0.22)", name="선행스팬2 (음운경계/구름대)", showlegend=False, legendrank=51), row=1, col=1)
    
    # 후행스팬 (Chikou Span) 26일 후행 오버레이
    chikou = close.shift(-26)
    fig.add_trace(go.Scatter(x=sub.index, y=chikou, mode="lines", line=dict(color="#e040fb", width=2.4, dash="solid"), name="후행스팬 (26일 후행)", showlegend=False, legendrank=50), row=1, col=1)

    # Bollinger squeeze markers / opposite line pattern
    try:
        bbw_med = bb_width.rolling(100, min_periods=20).median()
        squeeze = bb_width < bbw_med * 0.65
        upper_break = (close > bb_upper) & (close.shift(1) <= bb_upper.shift(1))
        lower_break = (close < bb_lower) & (close.shift(1) >= bb_lower.shift(1))
        for dt in list(close[(squeeze.shift(1).fillna(False)) & upper_break & (vr >= 1.2)].index[-4:]):
            dt_str = dt.strftime('%Y-%m-%d %H:%M') if hasattr(dt, 'strftime') else str(dt)
            lbl = f"<b>💥 BB 스퀴즈 돌파</b><br><span style='font-size:9px;color:#94a3b8;'>일시: {dt_str}</span><br>이유: 밴드 압축 후 상방 이탈 & 거래량 급증 ➔ <b>상승 돌파 타임</b>"
            # [CHART_TITLE_SEARCH: 🎓 엘리트 마스터 전용 종합 지표 차트 / 엘리트 기술분석 전용 차트] 아래 [BOXPOS_038] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_038_ELITE_render_elite_technique_charts] 엘리트 차트: BB 스퀴즈 돌파 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(x=dt, y=float(high.loc[dt]), xref="x", yref="y", text=lbl, showarrow=True, ax=-45, ay=-60, arrowhead=2, font=dict(color=P["up"], size=10), bgcolor="rgba(5,9,17,0.95)", bordercolor=P["up"], borderwidth=1.2, row=1, col=1)
        for dt in list(close[lower_break].index[-3:]):
            dt_str = dt.strftime('%Y-%m-%d %H:%M') if hasattr(dt, 'strftime') else str(dt)
            lbl = f"<b>🚨 BB 하단 이탈</b><br><span style='font-size:9px;color:#94a3b8;'>일시: {dt_str}</span><br>이유: 볼린저 밴드 하단선 하향 붕괴 ➔ <b>긴급 방어/매도 사유</b>"
            # [CHART_TITLE_SEARCH: 🎓 엘리트 마스터 전용 종합 지표 차트 / 엘리트 기술분석 전용 차트] 아래 [BOXPOS_039] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_039_ELITE_render_elite_technique_charts] 엘리트 차트: BB 하단 이탈 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(x=dt, y=float(low.loc[dt]), xref="x", yref="y", text=lbl, showarrow=True, ax=40, ay=55, arrowhead=2, font=dict(color=P["dn"], size=10), bgcolor="rgba(5,9,17,0.95)", bordercolor=P["dn"], borderwidth=1.2, row=1, col=1)
    except Exception:
        pass

    # DMI/ADX panel
    fig.add_trace(go.Scatter(x=sub.index, y=plus_di, mode="lines", line=dict(color="#ff4d6d", width=1.5), name="+DI", showlegend=False), row=2, col=1)
    fig.add_trace(go.Scatter(x=sub.index, y=minus_di, mode="lines", line=dict(color="#63b3ed", width=1.7), name="-DI", showlegend=False), row=2, col=1)
    fig.add_trace(go.Scatter(x=sub.index, y=adx, mode="lines", line=dict(color="#22d3ee", width=2.2), name="ADX", showlegend=False), row=2, col=1)
    for lv, col, nm in [(10, "rgba(0,212,168,0.35)", "매도벽 소화선 10"), (30, "rgba(255,77,109,0.35)", "매도세 경계 30")]:
        fig.add_hline(y=lv, line_color=col, line_dash="dash", line_width=1, row=2, col=1)
    fig = add_series_current_marker(fig, sub, adx, row=2, label="현재 DMI/ADX", panel="dmi", ind=ind, color="#22d3ee", price_fmt=",.1f")
    dmi_buy = (adx > minus_di) & (minus_di < 10) & (adx.diff(3) > 0) & (vr >= 1.15)
    dmi_sell = (minus_di > plus_di) & (adx.diff(3) > 0) & (close < ind["ma20"].reindex(sub.index))
    
    # DMI 매수 시그널 (충돌 방지 / 자동 밀어내기 탑재)
    last_buy_idx = -999
    buy_count_close = 0
    for dt in list(close[dmi_buy].index[-3:]):
        dt_idx = sub.index.get_loc(dt)
        if abs(dt_idx - last_buy_idx) <= 6:
            buy_count_close += 1
            ay_val = -50 - (buy_count_close * 55)
            ax_val = -50 + (buy_count_close * 15)
        else:
            buy_count_close = 0
            ay_val = -50
            ax_val = -50
        last_buy_idx = dt_idx
        dt_str = dt.strftime('%Y-%m-%d %H:%M') if hasattr(dt, 'strftime') else str(dt)
        lbl = f"<b>🟢 DMI 매수 시그널</b><br><span style='font-size:9px;color:#94a3b8;'>일시: {dt_str}</span><br>이유: -DI 10선 이하 극도 수렴 후 ADX 상승 반전 ➔ <b>매수 타이밍</b>"
        # [CHART_TITLE_SEARCH: 🎓 엘리트 마스터 전용 종합 지표 차트 / 엘리트 기술분석 전용 차트] 아래 [BOXPOS_040] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
        # [BOXPOS_040_ELITE_render_elite_technique_charts] 엘리트 차트: DMI 매수 시그널 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
        fig.add_annotation(x=dt, y=float(adx.loc[dt]), xref="x", yref="y2", text=lbl, showarrow=True, ax=ax_val, ay=ay_val, arrowhead=2, font=dict(color=P["up"], size=10), bgcolor="rgba(5,9,17,0.95)", bordercolor=P["up"], borderwidth=1.2)
        
    # DMI 매도 시그널 (충돌 방지 / 자동 밀어내기 탑재)
    last_sell_idx = -999
    sell_count_close = 0
    for dt in list(close[dmi_sell].index[-3:]):
        dt_idx = sub.index.get_loc(dt)
        if abs(dt_idx - last_sell_idx) <= 6:
            sell_count_close += 1
            ay_val = -50 - (sell_count_close * 55)
            ax_val = 45 - (sell_count_close * 15)
        else:
            sell_count_close = 0
            ay_val = -50
            ax_val = 45
        last_sell_idx = dt_idx
        dt_str = dt.strftime('%Y-%m-%d %H:%M') if hasattr(dt, 'strftime') else str(dt)
        lbl = f"<b>🔴 DMI 매도 시그널</b><br><span style='font-size:9px;color:#94a3b8;'>일시: {dt_str}</span><br>이유: -DI가 +DI를 데드크로스하며 ADX 강도 증가 ➔ <b>매도 타이밍</b>"
        # [CHART_TITLE_SEARCH: 🎓 엘리트 마스터 전용 종합 지표 차트 / 엘리트 기술분석 전용 차트] 아래 [BOXPOS_041] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
        # [BOXPOS_041_ELITE_render_elite_technique_charts] 엘리트 차트: DMI 매도 시그널 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
        fig.add_annotation(x=dt, y=float(minus_di.loc[dt]), xref="x", yref="y2", text=lbl, showarrow=True, ax=ax_val, ay=ay_val, arrowhead=2, font=dict(color=P["dn"], size=10), bgcolor="rgba(5,9,17,0.95)", bordercolor=P["dn"], borderwidth=1.2)

    # CCI + BI panel
    cci_colors = [P["up"] if v >= 100 else P["dn"] if v <= -100 else "rgba(99,179,237,0.45)" for v in cci.fillna(0)]
    fig.add_trace(go.Bar(x=sub.index, y=cci.clip(-250, 250), marker_color=cci_colors, name="CCI", showlegend=False, opacity=0.65), row=3, col=1, secondary_y=False)
    fig.add_trace(go.Scatter(x=sub.index, y=bi_norm, mode="lines", line=dict(color="#ff4d6d", width=1.8), name="BI", showlegend=False), row=3, col=1, secondary_y=True)
    for lv, col in [(100, "rgba(0,212,168,0.35)"), (-100, "rgba(255,77,109,0.35)"), (0, "rgba(255,255,255,0.18)")]:
        fig.add_hline(y=lv, line_color=col, line_dash="dash", line_width=1, row=3, col=1)
    fig = add_series_current_marker(fig, sub, cci, row=3, label="현재 CCI/BI", panel="cci", ind=ind, color=P["accent"], price_fmt=",.1f")
    cci_buy = ((cci > 100) & (cci.shift(1) <= 100) | ((cci > -100) & (cci.shift(1) <= -100))) & (minus_di < 10) & (bi > bi.shift(3)) & (vr >= 1.1)
    
    # CCI+DMI+BI 매수 시그널 (충돌 방지 / 자동 밀어내기 탑재)
    last_cci_idx = -999
    cci_count_close = 0
    for dt in list(close[cci_buy].index[-4:]):
        dt_idx = sub.index.get_loc(dt)
        if abs(dt_idx - last_cci_idx) <= 6:
            cci_count_close += 1
            ay_val = -55 - (cci_count_close * 55)
            ax_val = -55 + (cci_count_close * 15)
        else:
            cci_count_close = 0
            ay_val = -55
            ax_val = -55
        last_cci_idx = dt_idx
        dt_str = dt.strftime('%Y-%m-%d %H:%M') if hasattr(dt, 'strftime') else str(dt)
        lbl = f"<b>🟢 CCI+DMI+BI 공조 매수</b><br><span style='font-size:9px;color:#94a3b8;'>일시: {dt_str}</span><br>이유: CCI 기준선 돌파, -DI 저점 확인 및 주포 순매수 증가 ➔ <b>3중 강력 매수 적기</b>"
        # [CHART_TITLE_SEARCH: 🎓 엘리트 마스터 전용 종합 지표 차트 / 엘리트 기술분석 전용 차트] 아래 [BOXPOS_042] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
        # [BOXPOS_042_ELITE_render_elite_technique_charts] 엘리트 차트: CCI+DMI+BI 매수 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
        fig.add_annotation(x=dt, y=float(cci.loc[dt]), xref="x", yref="y3", text=lbl, showarrow=True, ax=ax_val, ay=ay_val, arrowhead=2, font=dict(color=P["up"], size=10), bgcolor="rgba(5,9,17,0.95)", bordercolor=P["up"], borderwidth=1.2)

    # MACD + RSI combined panel
    fig.add_trace(go.Scatter(x=sub.index, y=macd, mode="lines", line=dict(color="#22d3ee", width=1.8), name="MACD", showlegend=False), row=4, col=1)
    fig.add_trace(go.Scatter(x=sub.index, y=sig, mode="lines", line=dict(color="#fb923c", width=1.8), name="Signal", showlegend=False), row=4, col=1)
    fig.add_trace(go.Scatter(x=sub.index, y=(rsi - 50) * 50, mode="lines", line=dict(color="#e879f9", width=1.3, dash="dot"), name="RSI-50 scaled", showlegend=False), row=4, col=1)
    fig.add_hline(y=0, line_color="rgba(255,255,255,0.40)", line_width=1.3, row=4, col=1)
    fig = add_series_current_marker(fig, sub, macd, row=4, label="현재 MACD/RSI", panel="macd", ind=ind, color="#22d3ee", price_fmt=",.2f", yref="y5")
    rsi50_macd = (rsi > 50) & (rsi.shift(1) <= 50) & ((macd > sig) | (macd > 0))
    rsi70_dead = (rsi < 70) & (rsi.shift(1) >= 70) & (macd < sig) & (macd.shift(1) >= sig.shift(1))
    
    # RSI50+MACD 매수 (충돌 방지 / 자동 밀어내기 탑재)
    last_rsi_macd_idx = -999
    rsi_macd_count_close = 0
    for dt in list(close[rsi50_macd].index[-4:]):
        dt_idx = sub.index.get_loc(dt)
        if abs(dt_idx - last_rsi_macd_idx) <= 6:
            rsi_macd_count_close += 1
            ay_val = -55 - (rsi_macd_count_close * 55)
            ax_val = -50 + (rsi_macd_count_close * 15)
        else:
            rsi_macd_count_close = 0
            ay_val = -55
            ax_val = -50
        last_rsi_macd_idx = dt_idx
        dt_str = dt.strftime('%Y-%m-%d %H:%M') if hasattr(dt, 'strftime') else str(dt)
        lbl = f"<b>🟢 RSI50+MACD 매수 동조</b><br><span style='font-size:9px;color:#94a3b8;'>일시: {dt_str}</span><br>이유: RSI 50 상방 돌파 및 MACD 상승 추세 골든크로스 결합 ➔ <b>상승 전환 타임</b>"
        # [CHART_TITLE_SEARCH: 🎓 엘리트 마스터 전용 종합 지표 차트 / 엘리트 기술분석 전용 차트] 아래 [BOXPOS_043] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
        # [BOXPOS_043_ELITE_render_elite_technique_charts] 엘리트 차트: RSI50+MACD 매수 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
        fig.add_annotation(x=dt, y=float(macd.loc[dt]), xref="x", yref="y5", text=lbl, showarrow=True, ax=ax_val, ay=ay_val, arrowhead=2, font=dict(color=P["up"], size=10), bgcolor="rgba(5,9,17,0.95)", bordercolor=P["up"], borderwidth=1.2)
        
    # RSI70이탈+MACD 데드 (충돌 방지 / 자동 밀어내기 탑재)
    last_rsi_dead_idx = -999
    rsi_dead_count_close = 0
    for dt in list(close[rsi70_dead].index[-4:]):
        dt_idx = sub.index.get_loc(dt)
        if abs(dt_idx - last_rsi_dead_idx) <= 6:
            rsi_dead_count_close += 1
            ay_val = 55 + (rsi_dead_count_close * 55)
            ax_val = 50 + (rsi_dead_count_close * 15)
        else:
            rsi_dead_count_close = 0
            ay_val = 55
            ax_val = 50
        last_rsi_dead_idx = dt_idx
        dt_str = dt.strftime('%Y-%m-%d %H:%M') if hasattr(dt, 'strftime') else str(dt)
        lbl = f"<b>🔴 RSI70이탈+MACD 데드 크로스</b><br><span style='font-size:9px;color:#94a3b8;'>일시: {dt_str}</span><br>이유: RSI 과열권 이탈 및 MACD 하락 데드크로스 출현 ➔ <b>이격 조정 및 분할 매도</b>"
        # [CHART_TITLE_SEARCH: 🎓 엘리트 마스터 전용 종합 지표 차트 / 엘리트 기술분석 전용 차트] 아래 [BOXPOS_044] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
        # [BOXPOS_044_ELITE_render_elite_technique_charts] 엘리트 차트: RSI70 이탈+MACD 데드 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
        fig.add_annotation(x=dt, y=float(macd.loc[dt]), xref="x", yref="y5", text=lbl, showarrow=True, ax=ax_val, ay=ay_val, arrowhead=2, font=dict(color=P["dn"], size=10), bgcolor="rgba(5,9,17,0.95)", bordercolor=P["dn"], borderwidth=1.2)

    # 엘리트 종합 지표 차트 전체 스타일
    fig.update_layout(
        template="plotly_dark", height=(980 if mobile else 1220),
        paper_bgcolor=P["bg_base"], plot_bgcolor=P["bg_panel"],
        font=dict(color=P["txt"], family=FONT_MONO, size=(ELITE_TUNE['FONT_SIZE_MOBILE'] if mobile else ELITE_TUNE['FONT_SIZE_PC'])),
        margin=dict(l=ELITE_TUNE['MARGIN_LEFT'], r=ELITE_TUNE['MARGIN_RIGHT'], t=ELITE_TUNE['MARGIN_TOP'], b=ELITE_TUNE['MARGIN_BOTTOM']),
        title=dict(text=f"{display_name} · 엘리트 기술분석 전용 차트", font=dict(color=P["accent"], size=(ELITE_TUNE['TITLE_SIZE_MOBILE'] if mobile else ELITE_TUNE['TITLE_SIZE_PC']))),
        showlegend=False,
        xaxis_rangeslider_visible=False
    )
    for r in [1, 2, 3, 4]:
        fig.update_xaxes(row=r, col=1, showgrid=False, showticklabels=True, tickformatstops=HTS_TICKFORMATSTOPS, nticks=30, tickangle=-45, automargin=True, tickfont=dict(color=P["txt2"], size=10))
        fig.update_yaxes(row=r, col=1, gridcolor="rgba(255,255,255,0.08)", tickfont=dict(color=P["txt2"], size=10))
    fig.update_yaxes(title_text="가격/일목/BB", row=1, col=1)
    fig.update_yaxes(title_text="DMI/ADX", row=2, col=1, range=[0, max(60, float(pd.concat([plus_di, minus_di, adx]).max()) * 1.1)])
    fig.update_yaxes(title_text="CCI", row=3, col=1, secondary_y=False, range=[-250, 250])
    fig.update_yaxes(title_text="BI", row=3, col=1, secondary_y=True, showgrid=False)
    fig.update_yaxes(title_text="MACD/RSI", row=4, col=1)

    # ── [HTS 고도화] 각 서브 차트 영역에 상세 설명 배너 및 범례 추가 ──
    period_text = f"{sub.index[0].strftime('%Y-%m-%d')} ~ {sub.index[-1].strftime('%Y-%m-%d')}"
    add_row_banner(fig, "yaxis", "① 일목·볼린저·가격 구조", [
        ("캔들", P["accent"]), ("전환선", "#fb923c"), ("기준선", "#6366f1"),
        ("선행스팬1", "#00e676"), ("선행스팬2", "#ff1744"), ("후행스팬", "#e040fb")
    ], period_text, font_size=ELITE_TUNE["BANNER_FONT_SIZE"])
    add_row_banner(fig, "yaxis2", "② DMI/ADX 추세 강도", [
        ("+DI", "#ff4d6d"), ("-DI", "#63b3ed"), ("ADX", "#22d3ee")
    ], "DMI 10선 이하/30선 우위")
    add_row_banner(fig, "yaxis3", "③ CCI + BI 수급 강도", [
        ("CCI", P["accent"]), ("BI", "#ff4d6d")
    ], "CCI 100선 돌파 공조")
    add_row_banner(fig, "yaxis5", "④ MACD 0선 + RSI 50 동조", [
        ("MACD", "#22d3ee"), ("Signal", "#fb923c"), ("RSI-50", "#e879f9")
    ], "상승 모멘텀 가속")

    fig = apply_smart_annotation_layout(fig, sub, mobile=mobile, reserve_right_rail=True, chart_name="elite")
    fig = cleanup_old_chart_annotations(fig, sub, recent_bars=45)
    return fig



def compute_cci_dmi_bi_strategy(df: pd.DataFrame, ind: Dict) -> Dict:
    """CCI(20)+DMI(-DI)+BI 단기 매매 전략 계산.

    사용자 제공 전략:
    1) CCI 기간 20, 기준선 100/0/-100
    2) DMI는 -DI 중심, 기준선 10/30
    3) BI는 빨간 굵은 선으로 큰손 수급 방향 확인
    4) CCI 100 상향 돌파 + -DI 10선 아래 우하향 + BI 바닥권 우상향 = 핵심 매수
    """
    out = {"available": False}
    try:
        if df is None or len(df) < 40:
            out["reason"] = "CCI 전략 계산에 필요한 봉 수가 부족합니다."
            return out
        high = df["High"].astype(float)
        low = df["Low"].astype(float)
        close = df["Close"].astype(float)
        open_ = df["Open"].astype(float)
        vol = df["Volume"].astype(float).fillna(0)
        tp = (high + low + close) / 3
        sma_tp = tp.rolling(20, min_periods=10).mean()
        mad = (tp - sma_tp).abs().rolling(20, min_periods=10).mean()
        cci = (tp - sma_tp) / (0.015 * (mad + 1e-9))
        minus_di = ind["minus_di"].reindex(df.index).astype(float)
        adx = ind["adx"].reindex(df.index).astype(float)
        plus_di = ind["plus_di"].reindex(df.index).astype(float)
        vol_ratio = ind["vol_ratio"].reindex(df.index).replace([np.inf, -np.inf], np.nan).fillna(0).astype(float)
        ma20 = ind["ma20"].reindex(df.index).astype(float)
        # Bostian Intraday Intensity: ((2C-H-L)/(H-L))*Volume, 누적/평활
        raw_bi = ((2 * close - high - low) / ((high - low) + 1e-9)) * vol
        bi = raw_bi.rolling(10, min_periods=3).sum()
        bi_norm = bi / (bi.abs().rolling(80, min_periods=10).max() + 1e-9) * 100
        cci_cross_100 = (cci > 100) & (cci.shift(1) <= 100)
        cci_cross_m100 = (cci > -100) & (cci.shift(1) <= -100)
        minus_di_under10 = minus_di < 10
        minus_di_down = minus_di.diff(3) < 0
        bi_up = bi.diff(3) > 0
        bi_bottom_turn = (bi_norm.shift(3) < -10) & bi_up
        volume_ok = vol_ratio >= 1.05
        ma20_ok = close >= ma20
        buy_core = cci_cross_100 & minus_di_under10 & minus_di_down & bi_up & volume_ok
        buy_early = cci_cross_m100 & minus_di_under10 & minus_di_down & bi_bottom_turn & ma20_ok
        sell_core = ((cci < 100) & (cci.shift(1) >= 100)) | ((minus_di > 30) & (minus_di.diff(3) > 0)) | ((close < ma20) & (cci < 0))
        latest = {
            "CCI": float(cci.iloc[-1]) if np.isfinite(cci.iloc[-1]) else np.nan,
            "-DI": float(minus_di.iloc[-1]) if np.isfinite(minus_di.iloc[-1]) else np.nan,
            "ADX": float(adx.iloc[-1]) if np.isfinite(adx.iloc[-1]) else np.nan,
            "BI": float(bi_norm.iloc[-1]) if np.isfinite(bi_norm.iloc[-1]) else np.nan,
            "거래량배율": float(vol_ratio.iloc[-1]) if np.isfinite(vol_ratio.iloc[-1]) else np.nan,
        }
        score = 50.0
        reasons = []
        if cci.iloc[-1] > 100:
            score += 18; reasons.append("CCI 100선 위: 상승 추세 전환권")
        elif cci.iloc[-1] > -100 and cci.iloc[-2] <= -100:
            score += 10; reasons.append("CCI -100선 회복: 초기 반등")
        elif cci.iloc[-1] < -100:
            score -= 10; reasons.append("CCI -100선 아래: 약세/침체")
        if minus_di.iloc[-1] < 10 and minus_di.diff(3).iloc[-1] < 0:
            score += 20; reasons.append("-DI 10선 아래 우하향: 매도벽 소화")
        elif minus_di.iloc[-1] > 30:
            score -= 18; reasons.append("-DI 30선 위: 매도세 강함")
        if bi.diff(3).iloc[-1] > 0:
            score += 12; reasons.append("BI 우상향: 큰손 수급 개선")
        else:
            score -= 6; reasons.append("BI 개선 미확인")
        if vol_ratio.iloc[-1] >= 1.2:
            score += 8; reasons.append(f"거래량 {vol_ratio.iloc[-1]:.2f}배 확인")
        if close.iloc[-1] < ma20.iloc[-1]:
            score -= 8; reasons.append("주가 MA20 아래: 단기 추세 확인 필요")
        score = float(np.clip(score, 0, 100))
        if bool(buy_core.iloc[-1]) or score >= 78:
            decision, status = "강력 매수 후보", "good"
        elif bool(sell_core.iloc[-1]) or score <= 38:
            decision, status = "매도/관망", "bad"
        elif score >= 62:
            decision, status = "관찰 매수", "warn"
        else:
            decision, status = "대기", "info"
        out.update({
            "available": True,
            "cci": cci,
            "minus_di": minus_di,
            "adx": adx,
            "plus_di": plus_di,
            "bi": bi,
            "bi_norm": bi_norm,
            "buy_core": buy_core.fillna(False),
            "buy_early": buy_early.fillna(False),
            "sell_core": sell_core.fillna(False),
            "latest": latest,
            "score": score,
            "decision": decision,
            "status": status,
            "reasons": reasons[:6],
        })
    except Exception as e:
        out = {"available": False, "reason": str(e)}
    return out


def render_cci_dmi_bi_strategy_tab(df: pd.DataFrame, ind: Dict, display_name: str, unit: str, compact_mode: bool = False):
    render_section_title("CCI+DMI+BI 단기 매매전략", "CCI(20)·DMI(-DI)·BI 큰손 수급을 결합해 단기 매수/매도 타이밍을 판정합니다.")
    st.caption("설정: CCI 기간 20 / 기준선 100·0·-100, DMI는 -DI 중심 / 기준선 10·30, BI는 빨간 굵은 선으로 수급 방향 확인")
    res = compute_cci_dmi_bi_strategy(df, ind)
    if not res.get("available"):
        st.warning(f"CCI 전략 계산 불가: {res.get('reason', '데이터 부족')}")
        return
    latest = res["latest"]
    render_dashboard_cards([
        {"icon": "📊", "title": "CCI 전략 판정", "value": res["decision"], "caption": f"종합점수 {res['score']:.0f}/100", "status": res["status"], "help": "CCI 100 돌파, -DI 10선 아래 우하향, BI 우상향을 결합한 단기 매매 판정입니다."},
        {"icon": "📈", "title": "CCI(20)", "value": f"{latest['CCI']:.1f}" if np.isfinite(latest['CCI']) else "N/A", "caption": "100 이상 강세 / -100 이하 약세", "status": "good" if latest['CCI'] >= 100 else "bad" if latest['CCI'] <= -100 else "warn"},
        {"icon": "🔵", "title": "DMI -DI", "value": f"{latest['-DI']:.1f}" if np.isfinite(latest['-DI']) else "N/A", "caption": "10 이하 매도벽 소화 / 30 이상 매도세 강함", "status": "good" if latest['-DI'] < 10 else "bad" if latest['-DI'] > 30 else "warn"},
        {"icon": "🔴", "title": "BI 수급", "value": f"{latest['BI']:.1f}" if np.isfinite(latest['BI']) else "N/A", "caption": "우상향 시 큰손 수급 개선", "status": "good" if latest['BI'] > 0 else "warn"},
    ], cols_per_row=(1 if compact_mode else 4))
    render_info_lines("현재 판단 근거", res.get("reasons", []), icon="🧠")

    sub = df.tail(min(len(df), 180)).copy()
    cci = res["cci"].reindex(sub.index)
    minus_di = res["minus_di"].reindex(sub.index)
    bi_norm = res["bi_norm"].reindex(sub.index)
    buy_core = res["buy_core"].reindex(sub.index).fillna(False)
    buy_early = res["buy_early"].reindex(sub.index).fillna(False)
    sell_core = res["sell_core"].reindex(sub.index).fillna(False)
    ma20 = ind["ma20"].reindex(sub.index)

    fig = make_subplots(rows=4, cols=1, shared_xaxes=True, vertical_spacing=0.055, row_heights=[0.45, 0.19, 0.18, 0.18], specs=[[{}], [{}], [{}], [{}]])
    fig.add_trace(go.Candlestick(x=sub.index, open=sub["Open"], high=sub["High"], low=sub["Low"], close=sub["Close"], increasing_line_color=P["up"], decreasing_line_color=P["dn"], increasing_fillcolor="rgba(255,77,109,0.78)", decreasing_fillcolor="rgba(77,171,247,0.82)", showlegend=False), row=1, col=1)
    fig.add_trace(go.Scatter(x=sub.index, y=ma20, mode="lines", line=dict(color=P["ma20"], width=2), name="MA20", showlegend=False), row=1, col=1)
    fig = add_current_position_marker(fig, sub.index[-1], float(sub["Close"].iloc[-1]), row=1, col=1, label="CCI전략 현재가", price_fmt=",.0f", opinion=build_current_position_opinion(sub, ind, panel="price", value=float(sub["Close"].iloc[-1])))
    for dt in list(sub.index[buy_core.values])[-6:]:
        # [CHART_TITLE_SEARCH: CCI+DMI+BI 단기 매매전략 / CCI+DMI+BI 단기매매] 아래 [BOXPOS_045] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
        # [BOXPOS_045_CCI_DMI_BI_render_cci_dmi_bi_strategy_tab] CCI/DMI/BI 탭: 강력매수 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
        fig.add_annotation(x=dt, y=float(sub.loc[dt, "Low"]), text="<b>CCI+DMI+BI<br>강력매수</b>", showarrow=True, arrowhead=2, ax=-50, ay=55, font=dict(color=P["up"], size=10), bgcolor="rgba(5,9,17,0.92)", bordercolor=P["up"], borderwidth=1.4, row=1, col=1)
    for dt in list(sub.index[buy_early.values])[-4:]:
        # [CHART_TITLE_SEARCH: CCI+DMI+BI 단기 매매전략 / CCI+DMI+BI 단기매매] 아래 [BOXPOS_046] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
        # [BOXPOS_046_CCI_DMI_BI_render_cci_dmi_bi_strategy_tab] CCI/DMI/BI 탭: 초기매수 관찰 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
        fig.add_annotation(x=dt, y=float(sub.loc[dt, "Low"]), text="<b>초기매수 관찰</b>", showarrow=True, arrowhead=2, ax=40, ay=45, font=dict(color=P["warn"], size=10), bgcolor="rgba(5,9,17,0.92)", bordercolor=P["warn"], borderwidth=1.2, row=1, col=1)
    for dt in list(sub.index[sell_core.values])[-6:]:
        # [CHART_TITLE_SEARCH: CCI+DMI+BI 단기 매매전략 / CCI+DMI+BI 단기매매] 아래 [BOXPOS_047] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
        # [BOXPOS_047_CCI_DMI_BI_render_cci_dmi_bi_strategy_tab] CCI/DMI/BI 탭: 매도/관망 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
        fig.add_annotation(x=dt, y=float(sub.loc[dt, "High"]), text="<b>매도/관망</b>", showarrow=True, arrowhead=2, ax=40, ay=-45, font=dict(color=P["dn"], size=10), bgcolor="rgba(5,9,17,0.92)", bordercolor=P["dn"], borderwidth=1.2, row=1, col=1)

    cci_colors = [P["up"] if v >= 100 else P["dn"] if v <= -100 else "rgba(99,179,237,0.45)" for v in cci.fillna(0)]
    fig.add_trace(go.Bar(x=sub.index, y=cci.clip(-250, 250), marker_color=cci_colors, showlegend=False, name="CCI(20)"), row=2, col=1)
    for lv, col, txt in [(100, P["up"], "+100 매수돌파"), (0, "rgba(255,255,255,0.35)", "0"), (-100, P["dn"], "-100 침체")]:
        fig.add_hline(y=lv, line_color=col, line_dash="dash", line_width=1, row=2, col=1)
    fig = add_series_current_marker(fig, sub, cci, row=2, label="현재 CCI", panel="cci", ind=ind, color=P["accent"], price_fmt=",.1f")

    fig.add_trace(go.Scatter(x=sub.index, y=minus_di, mode="lines", line=dict(color="#3b82f6", width=2.4), showlegend=False, name="-DI"), row=3, col=1)
    fig.add_hline(y=10, line_color=P["up"], line_dash="dash", line_width=1.2, row=3, col=1)
    fig.add_hline(y=30, line_color=P["dn"], line_dash="dash", line_width=1.2, row=3, col=1)
    fig = add_series_current_marker(fig, sub, minus_di, row=3, label="현재 -DI", panel="dmi", ind=ind, color="#3b82f6", price_fmt=",.1f")
    fig.add_trace(go.Scatter(x=sub.index, y=bi_norm, mode="lines", line=dict(color="#ff4d6d", width=2.6), showlegend=False, name="BI"), row=4, col=1)
    fig.add_hline(y=0, line_color="rgba(255,255,255,0.25)", line_width=1, row=4, col=1)
    fig = add_series_current_marker(fig, sub, bi_norm, row=4, label="현재 BI", panel="bi", ind=ind, color="#ff4d6d", price_fmt=",.1f")

    fig.update_layout(template="plotly_dark", height=(820 if compact_mode else 1120), paper_bgcolor=P["bg_base"], plot_bgcolor=P["bg_panel"], font=dict(color=P["txt"], family=FONT_MONO), margin=dict(l=40, r=24, t=70, b=45), title=dict(text=f"{display_name} · CCI+DMI+BI 단기매매", font=dict(color=P["accent"], size=18)), showlegend=False, xaxis_rangeslider_visible=False)
    for r in [1, 2, 3, 4]:
        fig.update_xaxes(row=r, col=1, showgrid=False, tickformatstops=HTS_TICKFORMATSTOPS, tickangle=-45, tickfont=dict(color=P["txt2"], size=10))
        fig.update_yaxes(row=r, col=1, gridcolor="rgba(255,255,255,0.08)", tickfont=dict(color=P["txt2"], size=10))
    fig.update_yaxes(title_text="가격", row=1, col=1)
    fig.update_yaxes(title_text="CCI", row=2, col=1, range=[-250, 250])
    fig.update_yaxes(title_text="-DI", row=3, col=1, range=[0, max(45, float(minus_di.max()) * 1.15)])
    fig.update_yaxes(title_text="BI", row=4, col=1)
    fig = apply_smart_annotation_layout(fig, sub, mobile=compact_mode, reserve_right_rail=True, chart_name="cci_dmi_bi")
    fig = cleanup_old_chart_annotations(fig, sub, recent_bars=45)
    render_draggable_plotly_chart(fig, use_container_width=True)
    render_chart_box_meaning_panel("cci_dmi_bi", expanded=True, technical_lines=build_cci_commentary(res), conclusion=f"현재 단기전략 판정: {res.get('decision', 'N/A')} · 점수 {res.get('score', 0):.0f}/100")
    render_info_lines("CCI+DMI+BI 차트 해설", build_cci_commentary(res), icon="📊")
    render_figure_export_buttons(fig, f"{display_name}_cci_dmi_bi_strategy")
    st.divider()
    st.markdown("#### 매매 규칙 요약")
    st.dataframe(pd.DataFrame([
        {"조건": "CCI", "매수 기준": "CCI(20)가 +100선을 상향 돌파", "주의/매도": "CCI가 +100 아래로 재이탈 또는 -100 아래 약세"},
        {"조건": "DMI(-DI)", "매수 기준": "-DI가 10선 아래로 이탈하며 우하향", "주의/매도": "-DI가 30선 위로 상승하면 매도세 강함"},
        {"조건": "BI", "매수 기준": "BI가 바닥권에서 우상향", "주의/매도": "BI가 하락 전환하면 수급 약화"},
        {"조건": "거래량/MA20", "매수 기준": "거래량 증가와 MA20 위 가격", "주의/매도": "MA20 아래에서는 신뢰도 하락"},
    ]), use_container_width=True, hide_index=True)




def cleanup_old_chart_annotations(fig, df: pd.DataFrame, recent_bars: int = 45, keep_keywords: Optional[List[str]] = None):
    """과거 차트 설명 박스를 hover 표식으로 전환합니다.

    목적: 차트 위에 오래전 분석 풍선이 상시로 남아 현재 투자 판단을 방해하지 않도록 정리.
    - 최근 recent_bars 이내 주석은 유지
    - 오래된 주석은 숨기고 작은 마커만 남김
    - 마커에 마우스를 올리면 원래 설명이 표시됨
    """
    try:
        if df is None or df.empty or not getattr(fig.layout, 'annotations', None):
            return fig
        cutoff = pd.Timestamp(df.index[-min(max(recent_bars, 5), len(df))])
        keep_keywords = keep_keywords or ["긴급 매수", "긴급 매도", "현재", "현재가", "피보 현재가", "엘리트 현재가", "POC", "VAH", "VAL"]
        yref_row = {"y": 1, "y2": 2, "y3": 3, "y4": 3, "y5": 4, "y6": 5}
        annotations = list(fig.layout.annotations)

        def clean_text(x):
            out = html.unescape(str(x))
            out = re.sub(r"<br\s*/?>", "<br>", out, flags=re.IGNORECASE)
            out = re.sub(r"</?b>|</?strong>", "", out, flags=re.IGNORECASE)
            out = re.sub(r"<[^>]+>", "", out)
            return out.strip()

        for ann in annotations:
            try:
                xref = str(getattr(ann, "xref", ""))
                yref = str(getattr(ann, "yref", ""))
                text = str(getattr(ann, "text", ""))
                if xref != "x" or yref not in yref_row or not text:
                    continue
                if any(k in text for k in keep_keywords):
                    continue
                x0 = pd.Timestamp(getattr(ann, "x"))
                if x0 >= cutoff:
                    continue
                y0 = getattr(ann, "y", None)
                if y0 is None:
                    continue
                border = getattr(ann, "bordercolor", None) or P["accent"]
                row = yref_row.get(yref, 1)
                ann.update(visible=False)
                marker = go.Scatter(
                    x=[x0], y=[y0], mode="markers",
                    marker=dict(symbol="check", size=10, color=border, line=dict(color=border, width=1.5)),
                    showlegend=False,
                    hovertemplate=f"<b>과거 분석</b><br>{clean_text(text)}<br><span style='color:#9db4cf'>과거 신호는 차트 위 체크 표시만 남기고, 마우스를 올리거나 클릭해 상세를 확인합니다.</span><extra></extra>",
                    name="과거 분석",
                )
                try:
                    fig.add_trace(marker, row=row, col=1, secondary_y=False if row == 3 else None)
                except Exception:
                    fig.add_trace(marker, row=row, col=1)
            except Exception:
                continue
    except Exception:
        return fig
    return fig


def build_main_chart_commentary(display_name: str, trend_ctx: Dict, regime: Dict, trade_plan: Dict, scenario: Dict, flow_bias: str, focus_fib: Dict, unit: str, analysis_reliability: Optional[Dict] = None) -> List[str]:
    lines = [
        f"현재 구조는 **{trend_ctx['structure']}**, 레짐은 **{regime['regime']}**입니다. 오늘 대응은 지지 {fmt_price(trade_plan['support1'])}{unit} / 저항 {fmt_price(trade_plan['resist1'])}{unit} 돌파·이탈 여부가 핵심입니다.",
        f"실전 시그널은 **{trade_plan['signal_grade']}등급**이며, 1차 목표 {fmt_price(trade_plan['target1'])}{unit}, 방어선 {fmt_price(trade_plan['stop'])}{unit}입니다.",
        f"시나리오 확률은 상승 {scenario['bull_prob']:.0f}% / 하락 {scenario['bear_prob']:.0f}%입니다. 상승 확률이 높더라도 손절선 이탈 시 방어가 우선입니다.",
        f"최근 수급은 **{flow_bias}**입니다. 가격 상승과 수급 순유입이 동시에 나올 때 신뢰도가 높습니다.",
    ]
    if focus_fib:
        lines.append(f"강조된 Fib/가격 라벨은 현재 가장 가까운 핵심 반응대입니다. 특히 Fib {focus_fib.get('ratio')}({fmt_price(focus_fib.get('price', np.nan))}{unit})는 지지·저항 전환 여부를 확인하세요.")
    if analysis_reliability:
        lines.append(f"분석 신뢰도는 **{analysis_reliability['grade']}({analysis_reliability['score']:.0f}점)**입니다. 신뢰도가 낮을수록 추격보다 확인 매매가 유리합니다.")
    return lines


def build_fib_chart_commentary(main_fib: Dict, focus_fib: Dict, trade_plan: Dict, unit: str) -> List[str]:
    return [
        f"피보나치 차트의 핵심은 현재가가 메인 스윙의 어느 비율대에서 버티는지입니다. 0.382는 1차 회복선, 0.500은 균형선, 0.618은 추세 재개 판단선입니다.",
        f"현재 최중요 레벨은 Fib {focus_fib.get('ratio','N/A')} / {fmt_price(focus_fib.get('price', np.nan))}{unit}입니다. 이 가격에서 지지되면 눌림 매수 후보, 이탈하면 방어가 우선입니다." if focus_fib else "최중요 피보 레벨은 데이터 부족으로 산출되지 않았습니다.",
        f"실전 기준 지지 {fmt_price(trade_plan['support1'])}{unit}, 저항 {fmt_price(trade_plan['resist1'])}{unit}, 손절 {fmt_price(trade_plan['stop'])}{unit}을 함께 보세요.",
    ]


def build_cci_commentary(res: Dict) -> List[str]:
    if not res.get("available"):
        return ["CCI+DMI+BI 전략 계산 데이터가 부족합니다."]
    latest = res.get("latest", {})
    return [
        f"현재 CCI 전략 판정은 **{res.get('decision')}**, 점수는 **{res.get('score',0):.0f}/100**입니다.",
        f"CCI {latest.get('CCI', np.nan):.1f}, -DI {latest.get('-DI', np.nan):.1f}, BI {latest.get('BI', np.nan):.1f}, 거래량배율 {latest.get('거래량배율', np.nan):.2f}입니다.",
        "강한 매수 조건은 CCI +100 돌파, -DI 10선 아래 우하향, BI 우상향, 거래량 증가가 동시에 나오는 경우입니다.",
        "-DI가 30선 위로 올라가거나 CCI가 0선 아래로 밀리면 단기 매매는 관망 또는 방어가 유리합니다.",
    ]


def build_elite_chart_commentary(elite_model: Dict, elite_breakdown_rows: List[Dict]) -> List[str]:
    strong = [r for r in elite_breakdown_rows if str(r.get('현재판정','')).startswith('🟢')]
    weak = [r for r in elite_breakdown_rows if str(r.get('현재판정','')).startswith('🔴')]
    lines = [f"엘리트 모델 현재 판정은 **{elite_model.get('grade')}**, 점수는 **{elite_model.get('score',0):.0f}점**입니다. 액션은 **{elite_model.get('action')}**입니다."]
    if strong:
        lines.append("매수 우위 기법: " + ", ".join([str(x.get('기법')) for x in strong[:5]]))
    if weak:
        lines.append("방어 우위 기법: " + ", ".join([str(x.get('기법')) for x in weak[:5]]))
    if not strong and not weak:
        lines.append("대부분 기법이 중립권입니다. 추격보다 명확한 돌파/지지 확인 후 대응하세요.")
    return lines

def factor_radar(factors: Dict, fib_score: float):
    cats = ["모멘텀", "거래량", "타이밍", "재무", "밸류", "피보나치"]
    vals = [factors["momentum"], factors["volume"], factors["timing"], factors["quality"], factors["value"], fib_score]
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=vals + [vals[0]], theta=cats + [cats[0]], fill="toself", fillcolor="rgba(99,179,237,0.14)", line=dict(color=P["accent"], width=2), marker=dict(color=P["accent"], size=6), hovertemplate="%{theta}: %{r:.0f}점<br>현재 팩터 위치<extra></extra>"))
    avg_score = float(np.nanmean(vals)) if vals else 0.0
    # [CHART_TITLE_SEARCH: 기관 리서치 스타일 종합 리포트 / 멀티팩터 종합 진단] 아래 [BOXPOS_048] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
    # [BOXPOS_048_MULTIFACTOR_factor_radar] 멀티팩터 레이더: 현재 종합팩터 박스 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
    fig.add_annotation(x=0.5, y=1.05, xref="paper", yref="paper", showarrow=False, text=f"<b>📍 현재 종합 팩터 {avg_score:.0f}점</b><br><span style='font-size:10px'>60점 이상은 우호, 45점 이하는 방어 우선</span>", font=dict(size=11, color=P["accent"], family=FONT_MONO), bgcolor="rgba(5,9,17,0.90)", bordercolor=P["accent"], borderwidth=1)
    fig.update_layout(polar=dict(bgcolor="rgba(0,0,0,0)", radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(255,255,255,0.10)", tickfont=dict(color=P["txt2"], size=10)), angularaxis=dict(tickfont=dict(color=P["txt"], size=12, family=FONT_MONO))), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=380, margin=dict(l=20, r=20, t=55, b=20), showlegend=False, font=dict(color=P["txt"], family=FONT_MONO))
    return fig

def scenario_bar(scenario: Dict):
    fig = go.Figure()
    vals = [scenario["bull_prob"], scenario["base_prob"], scenario["bear_prob"]]
    labels = ["상승", "횡보", "하락"]
    fig.add_trace(go.Bar(x=labels, y=vals, marker_color=[P["up"], P["accent"], P["dn"]], text=[f"{v:.0f}%" for v in vals], textposition="outside", showlegend=False, hovertemplate="%{x} 시나리오: %{y:.0f}%<extra></extra>"))
    imax = int(np.argmax(vals)); dom = labels[imax]
    # [CHART_TITLE_SEARCH: 시나리오 대시보드 / 몬테카를로 모의 연산 시나리오] 아래 [BOXPOS_049] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
    # [BOXPOS_049_MULTIFACTOR_scenario_bar] 시나리오 막대: 현재 우세 시나리오 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
    fig.add_annotation(x=dom, y=vals[imax], text=f"📍 현재 우세<br>{dom} {vals[imax]:.0f}%", showarrow=True, arrowhead=2, ax=0, ay=-45, font=dict(color=P["accent"], size=11, family=FONT_MONO), bgcolor="rgba(5,9,17,0.92)", bordercolor=P["accent"], borderwidth=1)
    fig.update_layout(template="plotly_dark", height=330, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor=P["bg_panel"], font=dict(color=P["txt"], family=FONT_MONO), margin=dict(l=10, r=10, t=45, b=10), yaxis=dict(range=[0, 108], gridcolor="rgba(255,255,255,0.08)"))
    return fig

def _settings_idx(options, value, default_idx=0):
    try:
        return options.index(value)
    except Exception:
        return default_idx

# persisted user data

# ANALYSIS UPGRADE — Enhanced analysis engine
# ═══════════════════════════════════════════════════════════════


"""
🔬 ANALYSIS ENGINE UPGRADE — 세계 최고 수준 분석 엔진
   ■ Wilder's RSI / ATR / ADX (정확한 공식)
   ■ RSI 다이버전스 자동 탐지 (Regular & Hidden)
   ■ ATR 기반 포지션 사이징 (Kelly + Risk Management)
   ■ 향상된 마켓 레짐 (변동성 Percentile + 구조 분류)
   ■ 스마트머니 컨셉 (오더블록 / 페어밸류갭)
   ■ 거래량 프로파일 VA (Value Area)
   ■ 멀티 시그널 컨플루언스 엔진
"""


# ══════════════════════════════════════════════════════════════════════
#  1. 수정된 핵심 지표 (Wilder's 공식 적용)
# ══════════════════════════════════════════════════════════════════════

def calc_rsi_wilder(close: pd.Series, period: int = 14) -> pd.Series:
    """정확한 Wilder's RSI (RMA 스무딩)."""
    close = close.astype(float)
    delta = close.diff()

    gain = delta.clip(lower=0.0)
    loss = (-delta).clip(lower=0.0)

    # Wilder's smoothing = RMA = EMA(alpha=1/period)
    avg_gain = gain.ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean()
    avg_loss = loss.ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean()

    rs = avg_gain / (avg_loss + 1e-10)
    rsi = 100.0 - (100.0 / (1.0 + rs))

    rsi[avg_loss == 0] = 100.0
    return rsi

def calc_atr_wilder(df: pd.DataFrame, period: int = 14) -> pd.Series:
    """정확한 Wilder's ATR."""
    high = df["High"].astype(float)
    low = df["Low"].astype(float)
    close = df["Close"].astype(float)

    tr1 = high - low
    tr2 = (high - close.shift(1)).abs()
    tr3 = (low - close.shift(1)).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

    atr = tr.ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean()
    return atr

def calc_adx_wilder(df: pd.DataFrame, period: int = 14) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """정확한 Wilder's ADX / +DI / -DI."""
    high = df["High"].astype(float)
    low = df["Low"].astype(float)
    close = df["Close"].astype(float)

    up_move = high.diff()
    down_move = -low.diff()

    plus_dm = pd.Series(np.where((up_move > down_move) & (up_move > 0), up_move, 0.0),
                        index=df.index)
    minus_dm = pd.Series(np.where((down_move > up_move) & (down_move > 0), down_move, 0.0),
                         index=df.index)

    tr1 = high - low
    tr2 = (high - close.shift(1)).abs()
    tr3 = (low - close.shift(1)).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

    atr = tr.ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean()
    plus_di = 100.0 * plus_dm.ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean() / (atr + 1e-10)
    minus_di = 100.0 * minus_dm.ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean() / (atr + 1e-10)

    dx = 100.0 * (plus_di - minus_di).abs() / (plus_di + minus_di + 1e-10)
    adx = dx.ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean()

    return adx, plus_di, minus_di

# ══════════════════════════════════════════════════════════════════════
#  2. RSI 다이버전스 자동 탐지 (Regular & Hidden)
# ══════════════════════════════════════════════════════════════════════

def detect_rsi_divergence(close: pd.Series, rsi: pd.Series, lookback: int = 60) -> Dict:
    """RSI 다이버전스 자동 탐지."""
    close = close.astype(float).tail(lookback)
    rsi = rsi.astype(float).tail(lookback)

    if len(close) < 20:
        return {"type": "none", "strength": 0, "message": "데이터 부족"}

    highs_idx = []
    lows_idx = []

    n = len(close)
    order = min(5, n // 4)

    for i in range(order, n - order):
        window_high = close.iloc[i - order:i + order + 1]
        window_low = close.iloc[i - order:i + order + 1]

        if close.iloc[i] == window_high.max() and close.iloc[i] == window_high.iloc[order]:
            highs_idx.append(i)
        if close.iloc[i] == window_low.min() and close.iloc[i] == window_low.iloc[order]:
            lows_idx.append(i)

    result = {"type": "none", "strength": 0, "message": "뚜렷한 다이버전스 없음",
              "detail": "", "severity": "info"}

    # Regular Bearish Divergence
    if len(highs_idx) >= 2:
        i1, i2 = highs_idx[-2], highs_idx[-1]
        price_high1 = close.iloc[i1]
        price_high2 = close.iloc[i2]
        rsi_high1 = rsi.iloc[i1]
        rsi_high2 = rsi.iloc[i2]

        if price_high2 > price_high1 and rsi_high2 < rsi_high1:
            strength = min(100, abs(rsi_high1 - rsi_high2) * 3 + abs(price_high2 / price_high1 - 1) * 200)
            result = {
                "type": "bearish_regular",
                "strength": strength,
                "message": f"🔴 Regular Bearish Divergence: 가격은 신고가({price_high2:,.0f})이나 RSI는 하락({rsi_high1:.0f}→{rsi_high2:.0f}). 추세 약화·전환 경고.",
                "detail": f"가격: {price_high1:,.0f}→{price_high2:,.0f} (상승) vs RSI: {rsi_high1:.0f}→{rsi_high2:.0f} (하락)",
                "severity": "warn",
            }

    # Regular Bullish Divergence
    if len(lows_idx) >= 2 and result["type"] == "none":
        i1, i2 = lows_idx[-2], lows_idx[-1]
        price_low1 = close.iloc[i1]
        price_low2 = close.iloc[i2]
        rsi_low1 = rsi.iloc[i1]
        rsi_low2 = rsi.iloc[i2]

        if price_low2 < price_low1 and rsi_low2 > rsi_low1:
            strength = min(100, abs(rsi_low2 - rsi_low1) * 3 + abs(price_low1 / price_low2 - 1) * 200)
            result = {
                "type": "bullish_regular",
                "strength": strength,
                "message": f"🟢 Regular Bullish Divergence: 가격은 신저가({price_low2:,.0f})이나 RSI는 상승({rsi_low1:.0f}→{rsi_low2:.0f}). 하락 약화·반등 가능.",
                "detail": f"가격: {price_low1:,.0f}→{price_low2:,.0f} (하락) vs RSI: {rsi_low1:.0f}→{rsi_low2:.0f} (상승)",
                "severity": "ok",
            }

    # Hidden Bullish Divergence
    if len(lows_idx) >= 2 and result["type"] == "none":
        i1, i2 = lows_idx[-2], lows_idx[-1]
        price_low1 = close.iloc[i1]
        price_low2 = close.iloc[i2]
        rsi_low1 = rsi.iloc[i1]
        rsi_low2 = rsi.iloc[i2]

        if price_low2 > price_low1 and rsi_low2 < rsi_low1:
            result = {
                "type": "bullish_hidden",
                "strength": 60,
                "message": "📊 Hidden Bullish Divergence: 추세 지속 신호. 가격은 높은 저점, RSI는 낮은 저점.",
                "detail": "추세 지속형 매수 신호",
                "severity": "info",
            }

    # Hidden Bearish Divergence
    if len(highs_idx) >= 2 and result["type"] == "none":
        i1, i2 = highs_idx[-2], highs_idx[-1]
        price_high1 = close.iloc[i1]
        price_high2 = close.iloc[i2]
        rsi_high1 = rsi.iloc[i1]
        rsi_high2 = rsi.iloc[i2]

        if price_high2 < price_high1 and rsi_high2 > rsi_high1:
            result = {
                "type": "bearish_hidden",
                "strength": 60,
                "message": "📊 Hidden Bearish Divergence: 하락 추세 지속 신호. 가격은 낮은 고점, RSI는 높은 고점.",
                "detail": "추세 지속형 매도 신호",
                "severity": "info",
            }

    return result

# ══════════════════════════════════════════════════════════════════════
#  3. ATR 기반 포지션 사이징 (리스크 관리)
# ══════════════════════════════════════════════════════════════════════

def compute_position_sizing(current_price: float, atr: float, stop_price: float,
                            account_size: float = 10_000_000,
                            risk_pct: float = 1.0) -> Dict:
    """ATR 기반 포지션 사이징 (Volatility-Adjusted Risk Management)."""
    risk_per_share = abs(current_price - stop_price)

    if risk_per_share < atr * 0.3:
        risk_per_share = atr * 0.8
        stop_price = current_price - atr * 0.8 if stop_price < current_price else current_price + atr * 0.8

    risk_amount = account_size * (risk_pct / 100.0)
    max_shares = int(risk_amount / risk_per_share) if risk_per_share > 0 else 0
    max_investment = max_shares * current_price

    atr_stop_close = atr * 1.5      # 보수적
    atr_stop_medium = atr * 2.0     # 중간
    atr_stop_wide = atr * 3.0       # 넓음 (추세 추종용)

    win_rate = 0.55
    rr_ratio = 1.5
    kelly_pct = max(0, win_rate - (1 - win_rate) / rr_ratio)
    kelly_shares = int(account_size * kelly_pct * 0.5 / current_price) if current_price > 0 else 0  # Half-Kelly

    return {
        "risk_amount": risk_amount,
        "risk_per_share": risk_per_share,
        "max_shares": max_shares,
        "max_investment": max_investment,
        "investment_pct": max_investment / account_size * 100 if account_size > 0 else 0,
        "atr_stop_conservative": atr_stop_close,
        "atr_stop_medium": atr_stop_medium,
        "atr_stop_wide": atr_stop_wide,
        "kelly_pct": kelly_pct * 100,
        "kelly_shares": kelly_shares,
        "recommended_shares": min(max_shares, kelly_shares) if kelly_shares > 0 else max_shares,
        "account_size": account_size,
        "risk_pct": risk_pct,
    }

# ══════════════════════════════════════════════════════════════════════
#  4. 향상된 마켓 레짐 (변동성 Percentile + 구조적 분류)
# ══════════════════════════════════════════════════════════════════════

def market_regime_enhanced(ind: Dict) -> Dict:
    """향상된 마켓 레짐 분류."""
    close = ind["close"]
    atr = ind["atr"]
    adx = ind["adx"]
    bb_width = ind["bb_width"]
    vol_ratio = ind["vol_ratio"]

    ema20 = close.ewm(span=20, adjust=False, min_periods=1).mean()
    ema50 = close.ewm(span=50, adjust=False, min_periods=1).mean()
    ema200 = close.ewm(span=200, adjust=False, min_periods=1).mean()

    # 1) 변동성 Percentile
    atr_pct = (atr / (close + 1e-10)) * 100
    atr_pct_rank = float(atr_pct.tail(200).rank(pct=True).iloc[-1]) * 100

    # 2) 추세 구조 점수
    c = float(close.iloc[-1])
    trend_signals = [
        c > float(ema20.iloc[-1]),
        float(ema20.iloc[-1]) > float(ema50.iloc[-1]),
        float(ema50.iloc[-1]) > float(ema200.iloc[-1]) if len(ema200) >= 200 else True,
        float(adx.iloc[-1]) > 25,
        float(adx.iloc[-1]) > 20,
        float(vol_ratio.iloc[-1]) > 1.0,
    ]
    trend_score = sum(trend_signals)

    n_slope = min(10, len(ema20) - 1)
    ema_slope = (float(ema20.iloc[-1]) - float(ema20.iloc[-n_slope])) / \
                (abs(float(ema20.iloc[-n_slope])) + 1e-10)

    # 3) 스퀴즈 감지
    bb_mid = ind["bb_mid"]
    std20 = close.rolling(20, min_periods=1).std()
    keltner_upper = bb_mid + atr * 1.5
    keltner_lower = bb_mid - atr * 1.5
    squeeze = (float(bb_mid.iloc[-1]) + 2 * float(std20.iloc[-1]) < float(keltner_upper.iloc[-1])) and \
              (float(bb_mid.iloc[-1]) - 2 * float(std20.iloc[-1]) > float(keltner_lower.iloc[-1]))

    bbw_med = float(bb_width.rolling(100, min_periods=20).median().iloc[-1])
    bbw_now = float(bb_width.iloc[-1])

    # 4) 레짐 분류
    adx_val = float(adx.iloc[-1])

    if trend_score >= 5 and atr_pct_rank < 70:
        regime = "강한 추세장"
        strategy = "추세 추종 (눌림 매수, 손절 넓게, 비중 확대)"
    elif trend_score >= 4 and adx_val > 25:
        regime = "추세장"
        strategy = "추세 추종 (돌파/눌림 매수, 비중 유지)"
    elif trend_score <= 1 and atr_pct_rank < 70:
        regime = "강한 하락장"
        strategy = "방어 우선 (비중 축소, 매도 우세)"
    elif squeeze or bbw_now < bbw_med * 0.65:
        regime = "변동성 스퀴즈"
        strategy = "대기 (방향 확정 후 진입, 폭발적 움직임 임박 가능)"
    elif atr_pct_rank > 80:
        regime = "고변동 혼조장"
        strategy = "소극적 (비중 축소, 짧은 손절, 분할 매매)"
    elif adx_val < 20:
        regime = "박스권 (횡보)"
        strategy = "박스 매매 (지지 매수, 저항 매도)"
    else:
        regime = "전환 국면"
        strategy = "신중 접근 (방향 확인 후 소액 진입)"

    return {
        "regime": regime,
        "strategy": strategy,
        "trend_score": trend_score,
        "adx": adx_val,
        "atr_pct": float(atr_pct.iloc[-1]),
        "atr_pct_rank": atr_pct_rank,
        "ema_slope": ema_slope,
        "squeeze": squeeze,
        "volatility_level": "높음" if atr_pct_rank > 70 else "중간" if atr_pct_rank > 40 else "낮음",
        "ema20": float(ema20.iloc[-1]),
        "ema50": float(ema50.iloc[-1]),
        "ema200": float(ema200.iloc[-1]) if len(ema200) >= 200 else None,
    }

# ══════════════════════════════════════════════════════════════════════
#  5. 스마트머니 컨셉 (오더블록 / 페어밸류갭)
# ══════════════════════════════════════════════════════════════════════

def detect_smart_money_concepts(df: pd.DataFrame, lookback: int = 100) -> Dict:
    """스마트머니 컨셉 (Smart Money Concepts / ICT)."""
    sub = df.tail(min(len(df), lookback)).copy()
    if len(sub) < 20:
        return {"available": False, "order_blocks": [], "fvgs": [], "message": "데이터 부족"}

    highs = sub["High"].astype(float).values
    lows = sub["Low"].astype(float).values
    opens = sub["Open"].astype(float).values
    closes = sub["Close"].astype(float).values
    vols = sub["Volume"].astype(float).fillna(0).values
    dates = sub.index

    # ── 오더블록 탐지 ──
    order_blocks = []
    for i in range(2, len(sub) - 1):
        # 상승 오더블록
        if closes[i] > opens[i] and closes[i + 1] > closes[i]:
            if closes[i - 1] < opens[i - 1]:
                ob_high = max(opens[i - 1], closes[i - 1])
                ob_low = min(opens[i - 1], closes[i - 1])
                ob_vol = vols[i - 1]
                vol20 = np.mean(vols[max(0, i - 21):i - 1])
                if ob_vol > vol20 * 1.2:
                    order_blocks.append({
                        "type": "bullish",
                        "date": dates[i - 1],
                        "high": ob_high,
                        "low": ob_low,
                        "volume": ob_vol,
                        "vol_ratio": ob_vol / (vol20 + 1e-10),
                        "age_bars": len(sub) - 1 - (i - 1),
                    })

        # 하락 오더블록
        if closes[i] < opens[i] and closes[i + 1] < closes[i]:
            if closes[i - 1] > opens[i - 1]:
                ob_high = max(opens[i - 1], closes[i - 1])
                ob_low = min(opens[i - 1], closes[i - 1])
                ob_vol = vols[i - 1]
                vol20 = np.mean(vols[max(0, i - 21):i - 1])
                if ob_vol > vol20 * 1.2:
                    order_blocks.append({
                        "type": "bearish",
                        "date": dates[i - 1],
                        "high": ob_high,
                        "low": ob_low,
                        "volume": ob_vol,
                        "vol_ratio": ob_vol / (vol20 + 1e-10),
                        "age_bars": len(sub) - 1 - (i - 1),
                    })

    order_blocks = sorted(order_blocks, key=lambda x: x["age_bars"])[:5]

    # ── 페어밸류갭 탐지 ──
    fvgs = []
    for i in range(2, len(sub)):
        # Bullish FVG
        if lows[i] > highs[i - 2]:
            gap = lows[i] - highs[i - 2]
            gap_pct = gap / closes[i] * 100
            if gap_pct > 0.1:
                fvgs.append({
                    "type": "bullish",
                    "date": dates[i],
                    "gap_top": lows[i],
                    "gap_bottom": highs[i - 2],
                    "gap_size": gap,
                    "gap_pct": gap_pct,
                    "filled": False,
                    "age_bars": len(sub) - 1 - i,
                })

        # Bearish FVG
        if highs[i] < lows[i - 2]:
            gap = lows[i - 2] - highs[i]
            gap_pct = gap / closes[i] * 100
            if gap_pct > 0.1:
                fvgs.append({
                    "type": "bearish",
                    "date": dates[i],
                    "gap_top": lows[i - 2],
                    "gap_bottom": highs[i],
                    "gap_size": gap,
                    "gap_pct": gap_pct,
                    "filled": False,
                    "age_bars": len(sub) - 1 - i,
                })

    current_price = float(sub["Close"].iloc[-1])
    for fvg in fvgs:
        if fvg["type"] == "bullish" and current_price < fvg["gap_bottom"]:
            fvg["filled"] = True
        elif fvg["type"] == "bearish" and current_price > fvg["gap_top"]:
            fvg["filled"] = True

    fvgs = [f for f in fvgs if not f["filled"]]
    fvgs = sorted(fvgs, key=lambda x: x["age_bars"])[:5]

    return {
        "available": True,
        "order_blocks": order_blocks,
        "fvgs": fvgs,
        "current_price": current_price,
        "message": f"오더블록 {len(order_blocks)}개, 미충족 FVG {len(fvgs)}개 탐지" if order_blocks or fvgs else "유의미한 스마트머니 구조 미탐지",
    }

# ══════════════════════════════════════════════════════════════════════
#  6. 향상된 거래량 프로파일 (Value Area)
# ══════════════════════════════════════════════════════════════════════

def volume_profile_enhanced(df: pd.DataFrame, bins: int = 50) -> Dict:
    """향상된 거래량 프로파일 (Volume Profile + Value Area)."""
    if df.empty or len(df) < 10:
        return {"available": False, "poc": np.nan, "vah": np.nan, "val": np.nan}

    prices = df["Close"].astype(float)
    vols = df["Volume"].astype(float).fillna(0)

    mn, mx = float(prices.min()), float(prices.max())
    if np.isclose(mn, mx):
        return {"available": True, "poc": mn, "vah": mn, "val": mn,
                "va_pct": 100, "profile": []}

    edges = np.linspace(mn, mx, bins + 1)
    inds = np.clip(np.digitize(prices, edges, right=True), 1, len(edges) - 1)

    rows = []
    for i in range(1, len(edges)):
        mask = inds == i
        v = float(vols[mask].sum())
        rows.append({
            "low": float(edges[i - 1]),
            "high": float(edges[i]),
            "mid": (float(edges[i - 1]) + float(edges[i])) / 2,
            "volume": v,
        })

    vp = pd.DataFrame(rows)
    total_vol = float(vp["volume"].sum())
    vp["pct"] = vp["volume"] / (total_vol + 1e-10)

    poc_idx = int(vp["volume"].idxmax())
    poc = float(vp.loc[poc_idx, "mid"])

    # Value Area (CME 방식)
    target_pct = 0.70
    va_vol = vp.loc[poc_idx, "volume"]
    va_low_idx = poc_idx
    va_high_idx = poc_idx

    while va_vol / (total_vol + 1e-10) < target_pct:
        below_vol = vp.loc[va_low_idx - 1, "volume"] if va_low_idx > 0 else 0
        above_vol = vp.loc[va_high_idx + 1, "volume"] if va_high_idx < len(vp) - 1 else 0

        if below_vol >= above_vol and va_low_idx > 0:
            va_vol += below_vol
            va_low_idx -= 1
        elif va_high_idx < len(vp) - 1:
            va_vol += above_vol
            va_high_idx += 1
        elif va_low_idx > 0:
            va_vol += below_vol
            va_low_idx -= 1
        else:
            break

    vah = float(vp.loc[va_high_idx, "mid"])
    val = float(vp.loc[va_low_idx, "mid"])
    va_pct = va_vol / (total_vol + 1e-10) * 100

    return {
        "available": True,
        "poc": poc,
        "vah": vah,
        "val": val,
        "va_pct": va_pct,
        "profile": vp.to_dict("records"),
        "total_vol": total_vol,
        "above_va": float(prices.iloc[-1]) > vah,
        "below_va": float(prices.iloc[-1]) < val,
        "in_va": val <= float(prices.iloc[-1]) <= vah,
    }

# ══════════════════════════════════════════════════════════════════════
#  7. 향상된 컨플루언스 엔진 (Multi-Signal Weighted)
# ══════════════════════════════════════════════════════════════════════

def compute_confluence_enhanced(ind: Dict, regime: Dict, trade_plan: Dict,
                                rsi_div: Dict, smc: Dict, vp: Dict,
                                factors: Dict, focus_fib: Optional[Dict]) -> Dict:
    """향상된 컨플루언스 엔진 (Multi-Signal Weighted Scoring)."""
    score = 50.0
    reasons = []
    signals = {}

    # ── 1. 추세 방향 (25%) ──
    trend_score = 0
    if float(ind["close"].iloc[-1]) > float(ind["ma20"].iloc[-1]):
        trend_score += 1
    if float(ind["ma20"].iloc[-1]) > float(ind["ma60"].iloc[-1]):
        trend_score += 1
    if float(ind["adx"].iloc[-1]) > 25:
        trend_score += 1
    if regime.get("ema_slope", 0) > 0.01:
        trend_score += 1

    trend_norm = trend_score / 4.0
    trend_contribution = trend_norm * 25
    score += (trend_contribution - 12.5)
    signals["추세"] = f"{trend_norm * 100:.0f}%"
    if trend_score >= 3:
        reasons.append(f"강한 추세 정렬 ({trend_score}/4)")

    # ── 2. 모멘텀 (20%) ──
    mom_score = 0
    if factors["macd"] > factors["signal"]:
        mom_score += 1
    if factors["rsi"] > 50:
        mom_score += 1
    if factors["rsi"] < 70:
        mom_score += 1
    if factors["vol_spike"] > 1.2:
        mom_score += 1

    mom_norm = mom_score / 4.0
    mom_contribution = mom_norm * 20
    score += (mom_contribution - 10)
    signals["모멘텀"] = f"{mom_norm * 100:.0f}%"
    if mom_score >= 3:
        reasons.append(f"모멘텀 우세 ({mom_score}/4)")

    # ── 3. 구조 (피보나치) (20%) ──
    struct_score = 0
    if focus_fib:
        if str(focus_fib.get("ratio")) in ["0.618", "0.500", "0.382"]:
            struct_score += 2
        if float(focus_fib.get("strength", 0)) >= 60:
            struct_score += 1
        if focus_fib.get("role") == "지지 후보":
            struct_score += 1

    struct_norm = min(struct_score / 4.0, 1.0)
    struct_contribution = struct_norm * 20
    score += (struct_contribution - 10)
    signals["구조"] = f"{struct_norm * 100:.0f}%"
    if struct_score >= 3:
        reasons.append(f"피보나치 구조 양호 ({struct_score}/4)")

    # ── 4. 수급 (15%) ──
    flow_score = 0
    has_flow = float(ind.get("foreign_net", pd.Series([0])).abs().sum() +
                     ind.get("institution_net", pd.Series([0])).abs().sum()) > 0
    if has_flow:
        flow5 = float((ind["foreign_net"] + ind["institution_net"]).tail(5).sum())
        if flow5 > 0:
            flow_score += 2
        else:
            flow_score -= 1

    if smc.get("available"):
        cp = smc.get("current_price", 0)
        near_bullish_ob = any(
            ob["type"] == "bullish" and ob["low"] <= cp <= ob["high"] * 1.02
            for ob in smc.get("order_blocks", [])
        )
        if near_bullish_ob:
            flow_score += 1
            reasons.append("매수 오더블록 근처")

    flow_norm = (flow_score + 2) / 4.0
    flow_contribution = flow_norm * 15
    score += (flow_contribution - 7.5)
    signals["수급"] = f"{flow_norm * 100:.0f}%"

    # ── 5. 변동성 레짐 (10%) ──
    vol_rank = regime.get("atr_pct_rank", 50)
    if vol_rank < 70:
        score += 3
        signals["변동성"] = "적정"
    elif regime.get("squeeze"):
        score += 5
        signals["변동성"] = "스퀴즈"
        reasons.append("변동성 스퀴즈 (폭발 임박)")
    else:
        score -= 3
        signals["변동성"] = "높음"

    # ── 6. RSI 다이버전스 (10%) ──
    div = rsi_div.get("type", "none")
    if div == "bullish_regular":
        score += 8
        reasons.append("RSI Bullish Divergence (반등 신호)")
        signals["다이버전스"] = "🟢 매수"
    elif div == "bearish_regular":
        score -= 10
        reasons.append("RSI Bearish Divergence (전환 경고)")
        signals["다이버전스"] = "🔴 매도"
    elif div == "bullish_hidden":
        score += 4
        signals["다이버전스"] = "📈 지속"
    elif div == "bearish_hidden":
        score -= 5
        signals["다이버전스"] = "📉 지속"
    else:
        signals["다이버전스"] = "중립"

    if vp.get("available") and vp.get("in_va"):
        score += 2
        reasons.append("Value Area 내 위치 (균형)")

    score = float(np.clip(score, 0, 100))
    label = "매우 강함" if score >= 80 else "강함" if score >= 68 else "양호" if score >= 55 else "보통" if score >= 45 else "약함" if score >= 32 else "매우 약함"

    return {
        "score": score,
        "label": label,
        "reasons": reasons[:6],
        "signals": signals,
        "trend_alignment": trend_norm,
        "momentum_alignment": mom_norm,
    }

# ══════════════════════════════════════════════════════════════════════
#  8. 통합 업그레이드: compute_indicators 교체용
# ══════════════════════════════════════════════════════════════════════


def calc_supertrend(df: pd.DataFrame, period: int = 10, multiplier: float = 3.0) -> Tuple[pd.Series, pd.Series]:
    """정확한 SuperTrend 계산 (추세 추종 채널)."""
    high = df["High"].astype(float)
    low = df["Low"].astype(float)
    close = df["Close"].astype(float)
    
    hl = high - low
    hc = (high - close.shift(1)).abs()
    lc = (low - close.shift(1)).abs()
    tr = pd.concat([hl, hc, lc], axis=1).max(axis=1)
    
    atr = tr.ewm(alpha=1.0/period, adjust=False, min_periods=period).mean()
    if atr.isna().all():
        atr = tr.rolling(period, min_periods=1).mean()
        
    hl2 = (high + low) / 2
    basic_ub = hl2 + multiplier * atr
    basic_lb = hl2 - multiplier * atr
    
    final_ub = basic_ub.copy()
    final_lb = basic_lb.copy()
    
    for i in range(1, len(df)):
        # Upper band
        if basic_ub.iloc[i] < final_ub.iloc[i-1] or close.iloc[i-1] > final_ub.iloc[i-1]:
            final_ub.iloc[i] = basic_ub.iloc[i]
        else:
            final_ub.iloc[i] = final_ub.iloc[i-1]
            
        # Lower band
        if basic_lb.iloc[i] > final_lb.iloc[i-1] or close.iloc[i-1] < final_lb.iloc[i-1]:
            final_lb.iloc[i] = basic_lb.iloc[i]
        else:
            final_lb.iloc[i] = final_lb.iloc[i-1]
            
    supertrend = pd.Series(0.0, index=df.index)
    direction = pd.Series(1, index=df.index) # 1 for uptrend, -1 for downtrend
    
    for i in range(1, len(df)):
        if direction.iloc[i-1] == 1:
            if close.iloc[i] < final_lb.iloc[i]:
                direction.iloc[i] = -1
                supertrend.iloc[i] = final_ub.iloc[i]
            else:
                direction.iloc[i] = 1
                supertrend.iloc[i] = final_lb.iloc[i]
        else:
            if close.iloc[i] > final_ub.iloc[i]:
                direction.iloc[i] = 1
                supertrend.iloc[i] = final_lb.iloc[i]
            else:
                direction.iloc[i] = -1
                supertrend.iloc[i] = final_ub.iloc[i]
                
    return supertrend, direction

def calc_squeeze_momentum(df: pd.DataFrame, bb_period: int = 20, bb_mult: float = 2.0, kc_period: int = 20, kc_mult: float = 1.5) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """Squeeze Momentum Indicator (by LazyBear)."""
    close = df["Close"].astype(float)
    high = df["High"].astype(float)
    low = df["Low"].astype(float)
    
    # Bollinger Bands
    bb_mid = close.rolling(bb_period).mean()
    bb_std = close.rolling(bb_period).std()
    bb_upper = bb_mid + bb_mult * bb_std
    bb_lower = bb_mid - bb_mult * bb_std
    
    # Keltner Channels using EMA and ATR
    hl = high - low
    hc = (high - close.shift(1)).abs()
    lc = (low - close.shift(1)).abs()
    tr = pd.concat([hl, hc, lc], axis=1).max(axis=1)
    atr = tr.ewm(span=kc_period, adjust=False).mean()
    
    kc_mid = close.ewm(span=kc_period, adjust=False).mean()
    kc_upper = kc_mid + kc_mult * atr
    kc_lower = kc_mid - kc_mult * atr
    
    # Squeeze ON state: Bollinger Bands inside Keltner Channels
    squeeze_on = (bb_lower > kc_lower) & (bb_upper < kc_upper)
    
    # Momentum value
    hh = high.rolling(kc_period).max()
    ll = low.rolling(kc_period).min()
    mid = (hh + ll) / 2
    avg = (mid + bb_mid) / 2
    val = close - avg
    
    # Fast rolling linear regression
    n = kc_period
    x = np.arange(n)
    sum_x = x.sum()
    sum_x2 = (x**2).sum()
    denom = n * sum_x2 - (sum_x**2)
    
    def lr_slope_intercept(y_slice):
        if len(y_slice) < n:
            return 0.0
        y = y_slice
        sum_y = y.sum()
        sum_xy = (x * y).sum()
        slope = (n * sum_xy - sum_x * sum_y) / denom
        intercept = (sum_y - slope * sum_x) / n
        return slope * (n - 1) + intercept
        
    lr_val = val.rolling(n).apply(lr_slope_intercept, raw=True)
    return lr_val, squeeze_on, val



def calc_keltner_channel(df: pd.DataFrame, period: int = 20, multiplier: float = 1.5):
    close = df["Close"].astype(float)
    mid = close.ewm(span=period, adjust=False, min_periods=1).mean()
    atr = calc_atr_wilder(df, period) if "calc_atr_wilder" in globals() else calc_atr(df, period)
    return mid, mid + multiplier * atr, mid - multiplier * atr


def calc_donchian_channel(df: pd.DataFrame, period: int = 20):
    high = df["High"].astype(float).rolling(period, min_periods=1).max()
    low = df["Low"].astype(float).rolling(period, min_periods=1).min()
    return high, low, (high + low) / 2


def calc_hma(close: pd.Series, period: int = 55) -> pd.Series:
    close = close.astype(float)
    def wma(s: pd.Series, n: int) -> pd.Series:
        weights = np.arange(1, n + 1, dtype=float)
        return s.rolling(n, min_periods=1).apply(lambda x: float(np.dot(x, weights[-len(x):]) / weights[-len(x):].sum()), raw=True)
    half = max(int(period / 2), 1)
    root = max(int(np.sqrt(period)), 1)
    return wma(2 * wma(close, half) - wma(close, period), root)


def calc_psar(df: pd.DataFrame, step: float = 0.02, max_step: float = 0.2) -> pd.Series:
    high = df["High"].astype(float).values
    low = df["Low"].astype(float).values
    if len(df) == 0:
        return pd.Series(dtype=float, index=df.index)
    psar = np.zeros(len(df), dtype=float)
    bull = True
    af = step
    ep = high[0]
    psar[0] = low[0]
    for i in range(1, len(df)):
        prev = psar[i - 1]
        if bull:
            psar[i] = prev + af * (ep - prev)
            if i >= 2:
                psar[i] = min(psar[i], low[i-1], low[i-2])
            if low[i] < psar[i]:
                bull = False; psar[i] = ep; ep = low[i]; af = step
            elif high[i] > ep:
                ep = high[i]; af = min(af + step, max_step)
        else:
            psar[i] = prev + af * (ep - prev)
            if i >= 2:
                psar[i] = max(psar[i], high[i-1], high[i-2])
            if high[i] > psar[i]:
                bull = True; psar[i] = ep; ep = high[i]; af = step
            elif low[i] < ep:
                ep = low[i]; af = min(af + step, max_step)
    return pd.Series(psar, index=df.index)


def calc_mfi(df: pd.DataFrame, period: int = 14) -> pd.Series:
    tp = (df["High"].astype(float) + df["Low"].astype(float) + df["Close"].astype(float)) / 3
    mf = tp * df["Volume"].astype(float).fillna(0)
    pos = mf.where(tp.diff() > 0, 0.0).rolling(period, min_periods=1).sum()
    neg = mf.where(tp.diff() < 0, 0.0).rolling(period, min_periods=1).sum().abs()
    return 100 - (100 / (1 + pos / (neg + 1e-9)))


def calc_stoch_rsi(rsi: pd.Series, period: int = 14, smooth_k: int = 3, smooth_d: int = 3):
    rsi = rsi.astype(float)
    mn = rsi.rolling(period, min_periods=1).min()
    mx = rsi.rolling(period, min_periods=1).max()
    raw = (rsi - mn) / (mx - mn + 1e-9) * 100
    k = raw.rolling(smooth_k, min_periods=1).mean()
    d = k.rolling(smooth_d, min_periods=1).mean()
    return k, d


def calc_anchored_vwap(df: pd.DataFrame, lookback: int = 120) -> pd.Series:
    """최근 lookback 내 거래량 가중 스윙 저점/고점 중 더 가까운 핵심 피벗에 앵커를 둔 AVWAP."""
    if len(df) < 5:
        return calc_vwap(df)
    sub = df.tail(min(len(df), lookback))
    # 최근 변곡점 후보: 거래량이 큰 저점/고점 중 현재가와 방향성이 맞는 지점
    low_idx = sub["Low"].astype(float).idxmin()
    high_idx = sub["High"].astype(float).idxmax()
    anchor = low_idx if sub.index.get_loc(low_idx) >= sub.index.get_loc(high_idx) else high_idx
    base = df.loc[anchor:].copy()
    tp = (base["High"] + base["Low"] + base["Close"]) / 3
    vol = base["Volume"].astype(float).fillna(0)
    avwap_part = (tp * vol).cumsum() / (vol.cumsum() + 1e-9)
    out = pd.Series(np.nan, index=df.index, dtype=float)
    out.loc[avwap_part.index] = avwap_part
    return out.ffill()


# ──────────────────────────────────────────────────────────────
# v24.7 ELITE CHART ENGINE — latest overlays / deduplicated helpers
# ──────────────────────────────────────────────────────────────
def calc_vwma(df: pd.DataFrame, period: int = 20) -> pd.Series:
    """Volume Weighted Moving Average: 기관/세력 평균 체결 흐름을 더 민감하게 반영."""
    close = df["Close"].astype(float)
    vol = df["Volume"].astype(float).fillna(0)
    return (close * vol).rolling(period, min_periods=1).sum() / (vol.rolling(period, min_periods=1).sum() + 1e-9)


def calc_zlema(series: pd.Series, period: int = 34) -> pd.Series:
    """Zero-Lag EMA: 일반 EMA보다 늦게 꺾이는 단점을 줄인 최신 트렌드 추적선."""
    s = series.astype(float)
    lag = max(int((period - 1) / 2), 1)
    adj = s + (s - s.shift(lag))
    return adj.ewm(span=period, adjust=False, min_periods=1).mean()


def calc_t3(series: pd.Series, period: int = 8, volume_factor: float = 0.7) -> pd.Series:
    """Tillson T3: 단타 노이즈를 줄이면서 추세 전환을 빠르게 보여주는 부드러운 추세선."""
    s = series.astype(float)
    e1 = s.ewm(span=period, adjust=False, min_periods=1).mean()
    e2 = e1.ewm(span=period, adjust=False, min_periods=1).mean()
    e3 = e2.ewm(span=period, adjust=False, min_periods=1).mean()
    e4 = e3.ewm(span=period, adjust=False, min_periods=1).mean()
    e5 = e4.ewm(span=period, adjust=False, min_periods=1).mean()
    e6 = e5.ewm(span=period, adjust=False, min_periods=1).mean()
    a = float(volume_factor)
    c1 = -a ** 3
    c2 = 3 * a ** 2 + 3 * a ** 3
    c3 = -6 * a ** 2 - 3 * a - 3 * a ** 3
    c4 = 1 + 3 * a + a ** 3 + 3 * a ** 2
    return c1 * e6 + c2 * e5 + c3 * e4 + c4 * e3


def calc_chandelier_exit(df: pd.DataFrame, atr: pd.Series, period: int = 22, mult: float = 3.0) -> Tuple[pd.Series, pd.Series]:
    """Chandelier Exit: 보유자는 추세 스탑, 신규자는 추격 금지/손절 기준으로 사용."""
    high = df["High"].astype(float)
    low = df["Low"].astype(float)
    atr = atr.astype(float)
    long_stop = high.rolling(period, min_periods=1).max() - atr * mult
    short_stop = low.rolling(period, min_periods=1).min() + atr * mult
    return long_stop, short_stop


def calc_cpr_levels(df: pd.DataFrame) -> Dict[str, float]:
    """Central Pivot Range: 데이트레이더가 많이 쓰는 중심가/가치영역."""
    try:
        if len(df) < 2:
            row = df.iloc[-1]
        else:
            row = df.iloc[-2]
        h, l, c = float(row["High"]), float(row["Low"]), float(row["Close"])
        pivot = (h + l + c) / 3.0
        bc = (h + l) / 2.0
        tc = pivot * 2.0 - bc
        if tc < bc:
            tc, bc = bc, tc
        return {"CPR_TC": tc, "CPR_P": pivot, "CPR_BC": bc}
    except Exception:
        return {}


def add_latest_price_overlays(fig, df: pd.DataFrame, ind: Dict, show_cpr: bool = True, show_chandelier: bool = True, show_zlema: bool = True, price_label_items: Optional[List[Dict]] = None):
    """메인 가격 차트에 최신 실전 오버레이(ZLEMA/T3/VWMA, Chandelier, CPR)를 일괄 추가."""
    try:
        if show_zlema:
            for nm, key, col, wd, dash in [
                ("ZLEMA34", "zlema34", "#00e5ff", 1.55, "solid"),
                ("T3-8", "t3_8", "#ff5ec4", 1.45, "dot"),
                ("VWMA20", "vwma20", "#ffd166", 1.25, "dash"),
            ]:
                if key in ind:
                    fig.add_trace(go.Scatter(x=df.index, y=ind[key], mode="lines", name=nm,
                                             line=dict(color=col, width=wd, dash=dash), showlegend=False,
                                             hovertemplate=f"<b>{nm}</b> %{{y:,.0f}}<extra></extra>"), row=1, col=1)
        if show_chandelier and "ch_long" in ind and "ch_short" in ind:
            close = ind.get("close", df["Close"]).astype(float)
            ch_long = ind["ch_long"].where(close >= ind["ch_long"])
            ch_short = ind["ch_short"].where(close <= ind["ch_short"])
            fig.add_trace(go.Scatter(x=df.index, y=ch_long, mode="lines", name="Chandelier Long Stop",
                                     line=dict(color="rgba(0,212,168,0.80)", width=1.55, dash="dashdot"), showlegend=False,
                                     hovertemplate="<b>추세 스탑</b> %{y:,.0f}<extra></extra>"), row=1, col=1)
            fig.add_trace(go.Scatter(x=df.index, y=ch_short, mode="lines", name="Chandelier Short Stop",
                                     line=dict(color="rgba(255,77,109,0.80)", width=1.55, dash="dashdot"), showlegend=False,
                                     hovertemplate="<b>하락 스탑</b> %{y:,.0f}<extra></extra>"), row=1, col=1)
            try:
                last_close = float(close.iloc[-1]); stop = float(ind["ch_long"].iloc[-1] if last_close >= float(ind["ch_long"].iloc[-1]) else ind["ch_short"].iloc[-1])
                # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_050] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                # [BOXPOS_050_MAIN_add_latest_price_overlays] 메인 최신 오버레이: Chandelier ATR 스탑 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                fig.add_annotation(x=df.index[-1], y=stop, xref="x", yref="y",
                                   text=f"<b>🛡 ATR 스탑</b><br>{stop:,.0f}", showarrow=True, arrowhead=2, ax=42, ay=28,
                                   font=dict(size=9, color="#ffd166", family=FONT_MONO), bgcolor="rgba(5,9,17,0.92)",
                                   bordercolor="#ffd166", borderwidth=1)
            except Exception:
                pass
        if show_cpr:
            cpr = ind.get("cpr_levels") or calc_cpr_levels(df)
            for key, label, color, dash in [
                ("CPR_TC", "CPR 상단", "rgba(255,209,102,0.60)", "dot"),
                ("CPR_P", "CPR 중심", "rgba(255,209,102,0.90)", "solid"),
                ("CPR_BC", "CPR 하단", "rgba(255,209,102,0.60)", "dot"),
            ]:
                val = cpr.get(key, np.nan) if isinstance(cpr, dict) else np.nan
                if np.isfinite(val):
                    fig.add_hline(y=float(val), line_color=color, line_width=(1.45 if key == "CPR_P" else 0.95), line_dash=dash, row=1, col=1)
                    # [CHART_TITLE_SEARCH: 메인 차트] 아래 [BOXPOS_051] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
                    # [BOXPOS_051_MAIN_add_latest_price_overlays] 메인 최신 오버레이: CPR 가격 라벨 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
                    if isinstance(price_label_items, list):
                        price_label_items.append({"y": float(val), "text": f"{label} {float(val):,.0f}",
                                                  "color": color, "text_color": "#1a1a1a", "bgcolor": "rgba(255,232,160,0.94)",
                                                  "font_size": 8, "border_width": 1, "priority": 2, "label_prefix": "◀ "})
                    else:
                        fig.add_annotation(x=0.998, xref="paper", y=float(val), yref="y", text=f"{label} {float(val):,.0f}",
                                           showarrow=False, xanchor="right", yanchor="middle",
                                           font=dict(size=8, color="#1a1a1a", family=FONT_MONO), bgcolor="rgba(255,232,160,0.94)",
                                           bordercolor="rgba(255,209,102,0.85)", borderwidth=1, borderpad=2)
    except Exception:
        pass
    return fig

def compute_indicators_upgraded(df: pd.DataFrame) -> Dict:
    """업그레이드된 통합 지표 계산기.

    v23 차트팩: EMA21/50/200, HMA55, Keltner, Donchian, PSAR, MFI,
    StochRSI, Anchored VWAP까지 한 번에 계산해 중복 계산을 줄입니다.
    """
    close = df["Close"].astype(float)
    vol = df["Volume"].astype(float).fillna(0)

    ma20 = close.rolling(20, min_periods=1).mean()
    ma60 = close.rolling(60, min_periods=1).mean()
    ma120 = close.rolling(120, min_periods=1).mean()
    ema9 = close.ewm(span=9, adjust=False, min_periods=1).mean()
    ema21 = close.ewm(span=21, adjust=False, min_periods=1).mean()
    ema50 = close.ewm(span=50, adjust=False, min_periods=1).mean()
    ema200 = close.ewm(span=200, adjust=False, min_periods=1).mean()
    hma55 = calc_hma(close, 55)

    atr = calc_atr_wilder(df, 14)
    rsi = calc_rsi_wilder(close, 14)
    macd, signal, hist = calc_macd(close)
    bb_mid, bb_upper, bb_lower, bb_width, pct_b = calc_bbands(close)
    kc_mid, kc_upper, kc_lower = calc_keltner_channel(df, 20, 1.5)
    dc_high, dc_low, dc_mid = calc_donchian_channel(df, 20)
    vwap = calc_vwap(df)
    avwap = calc_anchored_vwap(df, 120)
    vwma20 = calc_vwma(df, 20)
    vwma60 = calc_vwma(df, 60)
    zlema34 = calc_zlema(close, 34)
    t3_8 = calc_t3(close, 8, 0.7)
    obv = calc_obv(df)
    mfi = calc_mfi(df, 14)
    stoch_k, stoch_d = calc_stoch_rsi(rsi, 14, 3, 3)
    psar = calc_psar(df)

    adx, plus_di, minus_di = calc_adx_wilder(df, 14)
    ch_long, ch_short = calc_chandelier_exit(df, atr, 22, 3.0)
    cpr_levels = calc_cpr_levels(df)

    vol20 = vol.rolling(20, min_periods=1).mean()
    vol50 = vol.rolling(50, min_periods=1).mean()
    zeros = pd.Series(0.0, index=df.index)

    supertrend, trend_dir = calc_supertrend(df, period=10, multiplier=3.0)
    sqz_val, sqz_on, _ = calc_squeeze_momentum(df, bb_period=20, bb_mult=2.0, kc_period=20, kc_mult=1.5)

    return {
        "close": close, "vol": vol, "ma20": ma20, "ma60": ma60, "ma120": ma120,
        "ema9": ema9, "ema21": ema21, "ema50": ema50, "ema200": ema200, "hma55": hma55,
        "atr": atr, "rsi": rsi, "macd": macd, "signal": signal, "hist": hist,
        "bb_mid": bb_mid, "bb_upper": bb_upper, "bb_lower": bb_lower, "bb_width": bb_width, "pct_b": pct_b,
        "kc_mid": kc_mid, "kc_upper": kc_upper, "kc_lower": kc_lower,
        "dc_high": dc_high, "dc_low": dc_low, "dc_mid": dc_mid,
        "vwap": vwap, "avwap": avwap, "vwma20": vwma20, "vwma60": vwma60, "zlema34": zlema34, "t3_8": t3_8,
        "ch_long": ch_long, "ch_short": ch_short, "cpr_levels": cpr_levels,
        "obv": obv, "mfi": mfi, "stoch_k": stoch_k, "stoch_d": stoch_d,
        "vol20": vol20, "vol50": vol50, "vol_ratio": vol / (vol20 + 1e-9),
        "adx": adx, "plus_di": plus_di, "minus_di": minus_di,
        "foreign_net": zeros.copy(), "institution_net": zeros.copy(), "individual_net": zeros.copy(),
        "supertrend": supertrend, "trend_dir": trend_dir,
        "sqz_val": sqz_val, "sqz_on": sqz_on, "psar": psar,
    }


# ═══════════════════════════════════════════════════════════════
# ELITE MASTER — Smart Money Concepts & VSA
# ═══════════════════════════════════════════════════════════════


"""
🦅 ELITE TRADER MASTER - 스마트머니 콘셉트(SMC), 와이코프, VSA 통합 분석 엔진
"""

def detect_smc_and_vsa(df, lookback=100):
    """
    세력의 흔적(Order Block, CHoCH, BOS)과 VSA(거래량 스프레드 분석)를 찾아냅니다.
    """
    sub = df.tail(min(len(df), lookback)).copy()
    if len(sub) < 20:
        return {'signals': [], 'lines': [], 'zones': []}

    signals = []  # 매수/매도 마커 (Selling Climax, Spring 등)
    lines = []    # 구조 파괴 선 (CHoCH, BOS)
    zones = []    # 오더블록(세력 매집/분배 구간)

    # 1. VSA (Volume Spread Analysis) - 와이코프 패턴 기반 매수/매도 타점
    vol_ma = sub['Volume'].rolling(20).mean()

    for i in range(20, len(sub)):
        idx = sub.index[i]
        vol = sub['Volume'].iloc[i]
        v_ma = vol_ma.iloc[i]
        o, h, l, c = sub['Open'].iloc[i], sub['High'].iloc[i], sub['Low'].iloc[i], sub['Close'].iloc[i]
        spread = h - l

        # 조건 1: Selling Climax (투매 절정 - 세력의 매집 시작점)
        if vol > v_ma * 2.0 and c > l + spread * 0.5 and o > l + spread * 0.5:
            if sub['Close'].iloc[i] < sub['Close'].iloc[i - 5]:
                signals.append({'date': idx, 'price': l, 'type': 'buy', 'label': '투매절정(SC)', 'color': '#00d4a8', 'desc': '개인의 투매를 세력이 받아낸 매집 신호'})

        # 조건 2: Buying Climax (매수 절정 - 세력의 차익 실현)
        elif vol > v_ma * 2.0 and c < h - spread * 0.5 and o < h - spread * 0.5:
            if sub['Close'].iloc[i] > sub['Close'].iloc[i - 5]:
                signals.append({'date': idx, 'price': h, 'type': 'sell', 'label': '매수절정(BC)', 'color': '#ff4d6d', 'desc': '개인의 추격 매수에 세력이 물량을 떠넘긴 신호'})

        # 조건 3: Spring / Upthrust (속임수 트랩)
        prev_lows = sub['Low'].iloc[i - 10:i].min()
        if l < prev_lows and c > prev_lows and vol > v_ma * 1.2:
            signals.append({'date': idx, 'price': l, 'type': 'buy', 'label': '스프링(Trap)', 'color': '#f59e0b', 'desc': '전저점을 깨서 개인 손절을 유도한 뒤 말아올린 초강력 매수 타점'})

    # 2. SMC (Smart Money Concepts) - 시장 구조 파괴 (CHoCH, BOS) 및 오더블록
    highs = []
    lows = []
    for i in range(5, len(sub) - 5):
        if sub['High'].iloc[i] == sub['High'].iloc[i - 5:i + 6].max():
            highs.append((sub.index[i], sub['High'].iloc[i], i))
        if sub['Low'].iloc[i] == sub['Low'].iloc[i - 5:i + 6].min():
            lows.append((sub.index[i], sub['Low'].iloc[i], i))

    # 강세장 전환 (Bullish CHoCH) & 오더블록 식별
    if len(highs) >= 2 and len(lows) >= 2:
        last_high = highs[-1]
        last_low = lows[-1]
        current_close = sub['Close'].iloc[-1]

        # 하락하던 중 이전 고점을 돌파 (CHoCH)
        if current_close > last_high[1]:
            lines.append({'x0': last_high[0], 'y0': last_high[1], 'x1': sub.index[-1], 'y1': last_high[1], 'label': '강세 전환 (CHoCH)', 'color': '#22d3ee'})

            ob_start_idx = last_low[2] - 3
            ob_end_idx = last_low[2]
            if ob_start_idx >= 0:
                ob_high = sub['High'].iloc[ob_start_idx:ob_end_idx + 1].max()
                ob_low = sub['Low'].iloc[ob_start_idx:ob_end_idx + 1].min()
                zones.append({'x0': sub.index[ob_start_idx], 'x1': sub.index[-1], 'y0': ob_low, 'y1': ob_high, 'color': 'rgba(0, 212, 168, 0.2)', 'label': '강세 오더블록 (매수 타점)'})

        # 상승하던 중 이전 저점을 붕괴 (Bearish CHoCH)
        elif current_close < last_low[1]:
            lines.append({'x0': last_low[0], 'y0': last_low[1], 'x1': sub.index[-1], 'y1': last_low[1], 'label': '약세 전환 (CHoCH)', 'color': '#ff4d6d'})

            ob_start_idx = last_high[2] - 3
            ob_end_idx = last_high[2]
            if ob_start_idx >= 0:
                ob_high = sub['High'].iloc[ob_start_idx:ob_end_idx + 1].max()
                ob_low = sub['Low'].iloc[ob_start_idx:ob_end_idx + 1].min()
                zones.append({'x0': sub.index[ob_start_idx], 'x1': sub.index[-1], 'y0': ob_low, 'y1': ob_high, 'color': 'rgba(255, 77, 109, 0.2)', 'label': '약세 오더블록 (매도 타점)'})

    return {'signals': signals, 'lines': lines, 'zones': zones}


# ═══════════════════════════════════════════════════════════════
# ELLIOTT WAVE MASTER — Fractal multi-cycle analysis
# ═══════════════════════════════════════════════════════════════


"""
🌊 ELLIOTT WAVE MASTER - 엘리어트 파동 심층 분석 엔진
   (프랙탈 멀티 사이클 & 지정 기간 완벽 지원본)
"""


# 스샷과 동일한 색상 테마 적용
COLOR_MAJOR_UP = 'rgba(255, 60, 60, 0.85)'   # 굵은 빨간선 (상위 상승파동)
COLOR_MAJOR_DN = 'rgba(60, 130, 255, 0.85)'  # 굵은 파란선 (상위 하락/조정파동)
COLOR_MINOR = 'rgba(200, 200, 200, 0.95)'    # 얇은 흰/회색선 (하위 파동)
COLOR_OVAL = 'rgba(255, 182, 193, 0.25)'     # 핑크색 조정구간 하이라이트

FIB_KEY_RATIOS = [0.236, 0.382, 0.500, 0.618, 0.764, 0.786, 0.854, 1.000, 1.272, 1.618, 2.618]

def get_elliott_pivots(df, is_kr, calc_atr, build_pivot_candidates, filter_pivots_for_krx, lookback=260):
    sub = df.copy()  # lookback 제한 없이 전체 기간 사용
    if len(sub) < 30:
        return []
    pivots = build_pivot_candidates(sub, orders=(5, 8, 13, 21))
    pivots = filter_pivots_for_krx(sub, pivots, is_kr=is_kr)
    for p in pivots:
        p['date'] = sub.index[p['idx']]
    return pivots

def force_fit_5_waves(sub_df, start_idx, end_idx, is_up):
    """지정된 구간 내에서 강제로 1,2,3,4,5 하위 파동 구조를 추출합니다."""
    chunk = sub_df.loc[start_idx:end_idx]
    if len(chunk) < 6:
        return []

    pts = [{'date': start_idx, 'price': chunk.loc[start_idx, 'Low' if is_up else 'High'], 'label': '0'}]
    times = chunk.index.tolist()
    step = len(times) // 5

    for i in range(1, 5):
        slice_idx = times[i * step: (i + 1) * step]
        if not slice_idx:
            slice_idx = [times[i * step - 1]]

        if (i % 2 == 1):  # 1, 3파 (추세방향)
            best_idx = chunk.loc[slice_idx, 'High' if is_up else 'Low'].idxmax() if is_up else chunk.loc[slice_idx, 'Low'].idxmin()
            pts.append({'date': best_idx, 'price': chunk.loc[best_idx, 'High' if is_up else 'Low'], 'label': str(i)})
        else:  # 2, 4파 (조정방향)
            best_idx = chunk.loc[slice_idx, 'Low' if is_up else 'High'].idxmin() if is_up else chunk.loc[slice_idx, 'High'].idxmax()
            pts.append({'date': best_idx, 'price': chunk.loc[best_idx, 'Low' if is_up else 'High'], 'label': str(i)})

    pts.append({'date': end_idx, 'price': chunk.loc[end_idx, 'High' if is_up else 'Low'], 'label': '5'})
    return pts

def force_fit_3_waves(sub_df, start_idx, end_idx, is_up):
    """지정된 구간 내에서 강제로 A, B, C 하위 파동 구조를 추출합니다."""
    chunk = sub_df.loc[start_idx:end_idx]
    if len(chunk) < 4:
        return []

    pts = [{'date': start_idx, 'price': chunk.loc[start_idx, 'High' if not is_up else 'Low'], 'label': '0'}]
    times = chunk.index.tolist()
    step = len(times) // 3

    # A파
    slice_a = times[step:step * 2]
    if not slice_a:
        slice_a = [times[step - 1]]
    best_a = chunk.loc[slice_a, 'Low' if not is_up else 'High'].idxmin() if not is_up else chunk.loc[slice_a, 'High'].idxmax()
    pts.append({'date': best_a, 'price': chunk.loc[best_a, 'Low' if not is_up else 'High'], 'label': 'A'})

    # B파 (트랩)
    slice_b = times[step * 2:-1]
    if not slice_b:
        slice_b = [times[-2]]
    best_b = chunk.loc[slice_b, 'High' if not is_up else 'Low'].idxmax() if not is_up else chunk.loc[slice_b, 'Low'].idxmin()
    pts.append({'date': best_b, 'price': chunk.loc[best_b, 'High' if not is_up else 'Low'], 'label': 'B'})

    # C파
    pts.append({'date': end_idx, 'price': chunk.loc[end_idx, 'Low' if not is_up else 'High'], 'label': 'C'})
    return pts

def extract_multi_cycles(df, pivots):
    """
    [핵심 로직] 전체 기간의 상위/하위 파동을 반복(135ABC-135ABC...)하여 분해합니다.
    [패치] 마지막 파동이 차트 끝부분(최근)까지 도달하지 못하는 문제 해결.
    """
    cycles = []
    if len(pivots) < 2:
        return cycles

    # 상위 파동(Major Waves)을 찾기 위해 큰 피벗만 추림
    major_pivots = [pivots[0]]
    for p in pivots[1:]:
        if p['score'] > 50:  # 신뢰도 높은 굵직한 피벗만 선택
            if major_pivots[-1]['type'] != p['type']:
                major_pivots.append(p)

    if len(major_pivots) < 2:
        major_pivots = pivots  # 피벗이 부족하면 전체 피벗 사용

    # 분석이 중간에 끊기지 않도록, 마지막 피벗과 차트 맨 끝단(현재가)을 강제로 연결
    if major_pivots[-1]['date'] < df.index[-1]:
        last_type = 'H' if major_pivots[-1]['type'] == 'L' else 'L'
        last_price = df.iloc[-1]['High'] if last_type == 'H' else df.iloc[-1]['Low']
        major_pivots.append({'idx': len(df) - 1, 'date': df.index[-1], 'price': last_price, 'type': last_type, 'score': 100})

    for i in range(len(major_pivots) - 1):
        p_start = major_pivots[i]
        p_end = major_pivots[i + 1]

        is_up = p_end['price'] > p_start['price']

        if is_up:
            sub_waves = force_fit_5_waves(df, p_start['date'], p_end['date'], is_up=True)
            cycle_type = 'Motive (1-2-3-4-5)'
        else:
            sub_waves = force_fit_3_waves(df, p_start['date'], p_end['date'], is_up=False)
            cycle_type = 'Corrective (A-B-C)'

        if sub_waves:
            cycles.append({
                'type': cycle_type,
                'is_up': is_up,
                'start_date': p_start['date'],
                'end_date': p_end['date'],
                'start_price': p_start['price'],
                'end_price': p_end['price'],
                'sub_waves': sub_waves
            })

    return cycles

def analyze_elliott_waves(df, ind, is_kr, current_price, calc_atr, build_pivot_candidates, filter_pivots_for_krx, detect_local_extrema, lookback=260):
    """메인 분석 함수. 현재 국면 분석과 전체 멀티 사이클을 모두 반환합니다."""
    sub = df.copy()
    if len(sub) < 30:
        return {'available': False, 'reason': '데이터 부족'}

    pivots = build_pivot_candidates(sub, orders=(3, 5, 8, 13, 21))
    pivots = filter_pivots_for_krx(sub, pivots, is_kr=is_kr)
    for p in pivots:
        p['date'] = sub.index[p['idx']]
    if len(pivots) < 4:
        return {'available': False, 'reason': '피벗 부족'}

    # 1. 전체 구간 멀티 사이클 (프랙탈 반복 구조) 추출
    multi_cycles = extract_multi_cycles(sub, pivots)

    # 2. 현재 상태(가장 마지막 사이클) 심층 분석
    current_cycle = multi_cycles[-1] if multi_cycles else None

    if not current_cycle:
        return {'available': False, 'reason': '파동 사이클 식별 실패'}

    cw_type = current_cycle['type']
    is_bull = current_cycle['is_up']

    # B파 트랩 및 패턴(지그재그/플랫/확장) 판별
    cor_analysis = {'available': False}
    if cw_type == 'Corrective (A-B-C)':
        sw = current_cycle['sub_waves']
        if len(sw) == 4:  # 0, A, B, C
            am = abs(sw[1]['price'] - sw[0]['price'])
            bm = abs(sw[2]['price'] - sw[1]['price'])
            cm = abs(sw[3]['price'] - sw[2]['price'])
            br = bm / (am + 1e-9)

            p_type, p_desc = "미정", "혼조세"
            if br < 0.618:
                p_type, p_desc = "지그재그형 (5-3-5)", "B파 반등이 얕고 C파 하락이 매우 깊은 강력한 조정입니다."
            elif br <= 1.05:
                p_type, p_desc = "플랫형 (3-3-5)", "B파가 A파를 대부분 되돌리는 수평 박스권 형태입니다."
            else:
                p_type, p_desc = "확장/불규칙형 (Expanded)", "B파가 기존 고점을 돌파해 완벽한 '불 트랩(Bull Trap)'을 형성한 뒤 폭락하는 가장 위험한 패턴입니다."

            cor_analysis = {
                'available': True, 'pattern_type': p_type, 'pattern_desc': p_desc,
                'a_move': am, 'b_retrace': br,
                'c_target': sw[2]['price'] - am if not is_bull else sw[2]['price'] + am
            }

    return {
        'available': True,
        'multi_cycles': multi_cycles,
        'current_cycle': current_cycle,
        'corrective': cor_analysis,
        'current_price': current_price,
        'trend_bias': 'up' if is_bull else 'down',
        'confidence': 85.0 if len(multi_cycles) >= 2 else 50.0
    }

def build_commentary(analysis, unit, fmt_price):
    mc = analysis['multi_cycles']
    cc = analysis['current_cycle']
    cor = analysis.get('corrective', {})

    motive_cnt = sum(1 for c in mc if c['is_up'])
    corr_cnt = sum(1 for c in mc if not c['is_up'])

    secs = []
    secs.append({
        'title': '1) 프랙탈 파동 구조 (전체 요약)',
        'body': f"분석 기간 동안 **상위 상승파동 {motive_cnt}개, 상위 하락파동 {corr_cnt}개**의 순환 사이클(135ABC 반복)이 식별되었습니다.\n\n이는 엘리어트 파동이론의 핵심인 **'상위 파동 속에 하위 파동이 존재한다(Fractal)'**는 대원칙을 차트에 그대로 투영한 결과입니다. 차트의 굵은 선은 상위 파동을, 얇은 선은 하위 파동을 의미합니다."
    })

    phase = "충동파 (1-2-3-4-5 진행)" if cc['is_up'] else "조정파 (A-B-C 진행)"
    secs.append({
        'title': '2) 현재 국면 (최근 사이클 상태)',
        'body': f"현재 시장은 **상위 {phase}** 국면에 진입해 있습니다.\n\n- 시작점: {cc['start_date'].strftime('%Y-%m-%d')} ({fmt_price(cc['start_price'])}{unit})\n- 추세 방향: {'📈 강세장' if cc['is_up'] else '📉 약세/조정장'}\n- 하위 파동 진행률: {len(cc['sub_waves'])-1}파 진행 (마지막까지 추적 완료)"
    })

    if cor.get('available'):
        secs.append({
            'title': '3) 🚨 조정파동 B파(트랩) 및 ABC 패턴 정밀 분석',
            'body': f"현재 식별된 조정 패턴은 **{cor['pattern_type']}**입니다.\n{cor['pattern_desc']}\n\n**B파 되돌림 비율**: A파의 {cor['b_retrace']*100:.1f}%\n\n*(이론 통찰: 조정파동의 B파는 기존 상위 추세 방향으로 다시 움직이며 투자자들을 안심시키는 완벽한 **속임수(Trap)** 역할을 합니다. B파 반등에 속아 추격 매수하지 않도록 극도로 주의해야 하며, C파 투매 목표가({fmt_price(cor['c_target'])}{unit} 부근)까지 인내해야 합니다.)*"
        })
    else:
        secs.append({
            'title': '3) 충동파(1-3-5) 대응 전략',

# [CHART_TITLE_SEARCH_FUNC] 차트제목검색: 엘리어트 프랙탈 멀티사이클 차트 / 엘리어트 프랙탈 분석
# [POSFUNC_ELLIOTT_CHART] 엘리어트 차트 파동 라벨 위치: render_elliott_chart() 안의 yshift/텍스트 x/y를 조정하세요.
            'body': "현재 상위 상승 사이클 진행 중입니다.\n\n**이론 통찰**:\n- **2파 눌림**: 1파를 전부 되돌리지 않는 선에서 최고의 매수 기회입니다.\n- **3파 폭발**: 가장 길고 강력한 주추세이므로 섣부른 익절 없이 끝까지 홀딩해야 합니다.\n- **5파 상투**: 보조지표 다이버전스가 자주 발생하며 군중의 탐욕이 극에 달하는 시점입니다. 이때 분할 익절을 준비해야 합니다."
        })

    secs.append({
        'title': '4) 분석의 한계와 실전 적용',
        'body': "본 엔진은 '프랙탈 구조'와 'B파 트랩' 이론을 로직화하여 차트에 분홍색 조정 구간과 함께 시각화했습니다.\n다만, 엘리어트 파동이론은 언제든 연장(Extension)과 미달(Failure) 등 변칙이 발생할 수 있으므로 절대 맹신해선 안 되며, 포지션 사이징 및 피보나치 수평 지지/저항선과 반드시 결합하여 사용하세요."
    })

    return secs

def render_elliott_chart(df, ind, analysis, display_name, unit, P, FONT_MONO, esc, fmt_price, st, go, make_subplots, mobile=False, chart_mode="프랙탈 이론 뷰"):
    # [엘리어트차트-튜닝] 엘리어트 차트 전용 튜닝 함수
    # 초보자 안내: 엘리어트/프랙탈 파동 차트입니다.
    # - display_name: 종목명
    # - analysis: 파동 분석 결과
    # - title, banner, margin, height를 바꾸면 이 차트의 전체 스타일이 바뀝니다.
    mc = analysis['multi_cycles']
    sub = df.copy()

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=(0.090 if not mobile else 0.075), row_heights=[0.72, 0.28])

    # 캔들스틱 (파동 선이 돋보이도록 캔들 불투명도 조절)
    fig.add_trace(go.Candlestick(x=sub.index, open=sub['Open'], high=sub['High'], low=sub['Low'], close=sub['Close'], increasing_line_color=P['up'], decreasing_line_color=P['dn'], increasing_fillcolor='rgba(255,77,109,0.5)', decreasing_fillcolor='rgba(77,171,247,0.5)', opacity=0.7, showlegend=False), row=1, col=1)
    fig = add_current_position_marker(fig, sub.index[-1], float(sub["Close"].iloc[-1]), row=1, col=1, label="파동 현재가", price_fmt=",.0f", opinion=build_current_position_opinion(sub, ind, panel="elliott", value=float(sub["Close"].iloc[-1])))

    # 멀티 사이클 순회하며 차트 그리기
    for cycle in mc:
        is_up = cycle['is_up']
        sw = cycle['sub_waves']

        # 1. 핑크색 조정구간 하이라이트
        if is_up and len(sw) == 6:
            # 2파 조정구간 하이라이트
            x0, x1 = sw[1]['date'], sw[3]['date']
            y0, y1 = sw[2]['price'] * 0.95, sw[1]['price'] * 1.05
            fig.add_shape(type="circle", xref="x", yref="y", x0=x0, y0=y0, x1=x1, y1=y1, fillcolor=COLOR_OVAL, line_color="rgba(255,100,100,0.2)", layer="below", row=1, col=1)
            # 4파 조정구간 하이라이트
            x0, x1 = sw[3]['date'], sw[5]['date']
            y0, y1 = sw[4]['price'] * 0.95, sw[3]['price'] * 1.05
            fig.add_shape(type="circle", xref="x", yref="y", x0=x0, y0=y0, x1=x1, y1=y1, fillcolor=COLOR_OVAL, line_color="rgba(255,100,100,0.2)", layer="below", row=1, col=1)

        elif not is_up and len(sw) == 4:
            # A, B 파동 전체(트랩구간) 하이라이트
            x0, x1 = sw[0]['date'], sw[2]['date']
            y0, y1 = sw[1]['price'] * 0.95, sw[0]['price'] * 1.05
            fig.add_shape(type="circle", xref="x", yref="y", x0=x0, y0=y0, x1=x1, y1=y1, fillcolor=COLOR_OVAL, line_color="rgba(255,100,100,0.2)", layer="below", row=1, col=1)
            # 텍스트로 '조정파동' 명시
            # [CHART_TITLE_SEARCH: 엘리어트 프랙탈 멀티사이클 차트 / 엘리어트 프랙탈 분석] 아래 [BOXPOS_052] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_052_ELLIOTT_render_elliott_chart] 엘리어트: 조정파동 Trap 라벨 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(x=sw[1]['date'], y=sw[0]['price'] * 1.08, text="<b>조정파동 (Trap)</b>", showarrow=False, font=dict(color="rgba(255,100,100,0.9)", size=14), row=1, col=1)

        # 2. 하위 파동 (얇은 선) 그리기
        xs = [p['date'] for p in sw]
        ys = [p['price'] for p in sw]
        fig.add_trace(go.Scatter(x=xs, y=ys, mode='lines', line=dict(color=COLOR_MINOR, width=1.5), hoverinfo='skip', showlegend=False), row=1, col=1)

        # 하위 파동 번호/알파벳 라벨 붙이기
        for p in sw[1:]:
            lbl = p['label']
            offset = 20 if lbl in ['1', '3', '5', 'B'] else -20
            # [CHART_TITLE_SEARCH: 엘리어트 프랙탈 멀티사이클 차트 / 엘리어트 프랙탈 분석] 아래 [BOXPOS_053] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_053_ELLIOTT_render_elliott_chart] 엘리어트: 하위 파동 번호 라벨 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(x=p['date'], y=p['price'], text=f"<b>{lbl}파</b>", showarrow=False, yshift=offset, font=dict(size=11, color=COLOR_MINOR), row=1, col=1)

        # 3. 상위 파동 (굵은 선) 그리기
        major_color = COLOR_MAJOR_UP if is_up else COLOR_MAJOR_DN
        major_text = "<b>상위파동 (Motive)</b>" if is_up else "<b>상위파동 (Corrective)</b>"
        fig.add_trace(go.Scatter(x=[cycle['start_date'], cycle['end_date']], y=[cycle['start_price'], cycle['end_price']], mode='lines', line=dict(color=major_color, width=4), hoverinfo='skip', showlegend=False), row=1, col=1)

        # 상위 파동 방향 라벨
        mid_date = cycle['start_date'] + (cycle['end_date'] - cycle['start_date']) / 2
        mid_price = (cycle['start_price'] + cycle['end_price']) / 2
        # [CHART_TITLE_SEARCH: 엘리어트 프랙탈 멀티사이클 차트 / 엘리어트 프랙탈 분석] 아래 [BOXPOS_054] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
        # [BOXPOS_054_ELLIOTT_render_elliott_chart] 엘리어트: 주요 상승/조정 파동 라벨 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
        fig.add_annotation(x=mid_date, y=mid_price, text=major_text, showarrow=False, font=dict(size=12, color=major_color), yshift=30 if is_up else -30, row=1, col=1)

    # ── 135ABC 반복 구조 직접 표기 v35 ──
    # 차트 상단 가로줄이 아니라, 전체 기간의 가격 흐름을 따라 각 구간 위에 직접 1·3·5·A·B·C를 반복 표시합니다.
    try:
        _hi = float(sub['High'].astype(float).max())
        _lo = float(sub['Low'].astype(float).min())
        _yr = max(_hi - _lo, abs(_hi) * 0.05, 1e-9)
        _close_s = sub['Close'].astype(float)
        try:
            _atr_s = ind.get('atr', pd.Series(index=sub.index, dtype=float)).reindex(sub.index).astype(float).ffill().bfill()
            _atr_med = float(np.nanmedian(_atr_s.values)) if len(_atr_s) else _yr * 0.025
        except Exception:
            _atr_s = pd.Series(_yr * 0.025, index=sub.index)
            _atr_med = _yr * 0.025
        _offset_base = max(_atr_med * 1.25, _yr * 0.030)
        _pattern = ["1", "3", "5", "A", "B", "C"]
        # 전체 기간에 고르게 표시. 너무 과밀하지 않게 36~96개 범위로 제한합니다.
        _slot_count = int(np.clip(len(sub) // (7 if not mobile else 10), 30 if mobile else 42, 64 if mobile else 96))
        _n = max(len(sub.index), 1)

        for j in range(_slot_count):
            try:
                _idx = int(round((j + 0.5) * (_n - 1) / max(_slot_count, 1)))
                _idx = int(np.clip(_idx, 0, _n - 1))
                _dt = sub.index[_idx]
                _tok = _pattern[j % len(_pattern)]
                _is_motive = _tok in ["1", "3", "5"]
                _col = COLOR_MAJOR_UP if _is_motive else COLOR_MAJOR_DN
                _price = float(_close_s.iloc[_idx])
                try:
                    _atr_here = float(_atr_s.iloc[_idx]) if np.isfinite(float(_atr_s.iloc[_idx])) else _offset_base
                except Exception:
                    _atr_here = _offset_base
                _off = max(_atr_here * 1.10, _offset_base)
                # 1/3/5는 가격 위, A/B/C는 가격 아래에 직접 표시합니다.
                _yy = _price + _off if _is_motive else _price - _off
                _yy = float(np.clip(_yy, _lo + _yr * 0.06, _hi - _yr * 0.04))
                fig.add_annotation(
                    x=_dt, y=_yy, xref="x", yref="y",
                    text=f"<b>{_tok}</b>", showarrow=False,
                    xanchor="center", yanchor="middle", align="center",
                    font=dict(size=(8 if mobile else 10), color=_col, family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.66)", bordercolor=_col, borderwidth=1,
                    borderpad=2, opacity=0.88,
                    row=1, col=1,
                )
            except Exception:
                continue

        # 실제 탐지된 상위 사이클 구간 중앙에는 더 큰 1·3·5 / A·B·C 라벨을 직접 표시합니다.
        for j, c in enumerate(mc):
            try:
                sw = c.get('sub_waves', []) or []
                if len(sw) < 2:
                    continue
                is_up_cycle = bool(c.get('is_up'))
                cycle_token = "1·3·5" if is_up_cycle else "A·B·C"
                cycle_color = COLOR_MAJOR_UP if is_up_cycle else COLOR_MAJOR_DN
                mid_dt = c['start_date'] + (c['end_date'] - c['start_date']) / 2
                try:
                    _seg = sub.loc[(sub.index >= c['start_date']) & (sub.index <= c['end_date'])]
                    if not _seg.empty:
                        seg_hi = float(_seg['High'].max())
                        seg_lo = float(_seg['Low'].min())
                        mid_y = seg_hi - (seg_hi - seg_lo) * (0.10 if is_up_cycle else 0.22)
                    else:
                        mid_y = (float(c['start_price']) + float(c['end_price'])) / 2
                except Exception:
                    mid_y = (float(c['start_price']) + float(c['end_price'])) / 2
                mid_y = float(np.clip(mid_y, _lo + _yr * 0.10, _hi - _yr * 0.05))
                fig.add_annotation(
                    x=mid_dt, y=mid_y, xref="x", yref="y",
                    text=f"<b>{cycle_token}</b><br><span style='font-size:9px'>135ABC 반복</span>",
                    showarrow=False,
                    xanchor="center", yanchor="middle", align="center",
                    font=dict(size=(10 if mobile else 13), color=cycle_color, family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.86)", bordercolor=cycle_color, borderwidth=1.2,
                    borderpad=4, opacity=0.96,
                    row=1, col=1,
                )

                # 실제 하위 피벗 위치에도 1/3/5/A/B/C를 직접 강조 표시합니다.
                for p in sw[1:]:
                    try:
                        lbl = str(p.get('label', ''))
                        if lbl not in ['1', '3', '5', 'A', 'B', 'C']:
                            continue
                        is_motive_token = lbl in ['1', '3', '5']
                        token_color = COLOR_MAJOR_UP if is_motive_token else COLOR_MAJOR_DN
                        yshift = 42 if is_motive_token else -42
                        fig.add_annotation(
                            x=p['date'], y=p['price'], xref="x", yref="y",
                            text=f"<b>{lbl}</b>", showarrow=False,
                            yshift=yshift,
                            xanchor="center", yanchor="middle", align="center",
                            font=dict(size=(10 if mobile else 13), color=token_color, family=FONT_MONO),
                            bgcolor="rgba(5,9,17,0.72)", bordercolor=token_color, borderwidth=1,
                            borderpad=3, opacity=0.94,
                            row=1, col=1,
                        )
                    except Exception:
                        continue
            except Exception:
                continue
    except Exception:
        pass

    # 거래량 추가
    vc = ["rgba(255,77,109,0.50)" if c >= o else "rgba(77,171,247,0.50)" for o, c in zip(sub['Open'], sub['Close'])]
    fig.add_trace(go.Bar(x=sub.index, y=sub['Volume'], marker_color=vc, showlegend=False), row=2, col=1)
    fig = add_series_current_marker(fig, sub, sub['Volume'], row=2, label="파동 현재 거래량", panel="volume", ind=ind, color=P["warn"], price_fmt=",.0f")

    pt = f"{sub.index[0].strftime('%Y-%m-%d')} ~ {sub.index[-1].strftime('%Y-%m-%d')}"
    # 엘리어트 차트 전체 스타일
    _elliott_margin = dict(l=ELLIOTT_TUNE['MARGIN_LEFT'], r=ELLIOTT_TUNE['MARGIN_RIGHT'], t=max(ELLIOTT_TUNE['MARGIN_TOP'], 138), b=ELLIOTT_TUNE['MARGIN_BOTTOM']) if not mobile else dict(l=25, r=16, t=104, b=46)
    fig.update_layout(template='plotly_dark', height=(860 if mobile else 1090), paper_bgcolor=P['bg_base'], plot_bgcolor=P['bg_panel'], font=dict(color=P['txt'], family=FONT_MONO, size=(ELLIOTT_TUNE['FONT_SIZE_MOBILE'] if mobile else ELLIOTT_TUNE['FONT_SIZE_PC'])), margin=_elliott_margin, title=dict(text=f"{display_name} · Multi-Cycle Fractal Model", font=dict(size=(ELLIOTT_TUNE['TITLE_SIZE_MOBILE'] if mobile else ELLIOTT_TUNE['TITLE_SIZE_PC']), color=P['accent'])), xaxis_rangeslider_visible=False, showlegend=False)

    # X축 표시 범위: 엘리어트 파동의 향후 진행 여지를 보기 위해 마지막 봉 이후 1개월까지 확장
    _elliott_x_end = pd.Timestamp(sub.index[-1]) + pd.DateOffset(months=1)
    fig.update_xaxes(range=[sub.index[0], _elliott_x_end])
    for r in [1, 2]:
        fig.update_xaxes(row=r, col=1, showgrid=False, showticklabels=True, tickformatstops=HTS_TICKFORMATSTOPS, nticks=30, tickangle=-45, automargin=True)
        fig.update_yaxes(row=r, col=1, gridcolor='rgba(255,255,255,0.07)')
    fig.update_yaxes(title_text='Volume', row=2, col=1)

    add_row_banner(fig, "yaxis", "① 엘리어트 프랙탈 멀티사이클", [("상위 상승파동", COLOR_MAJOR_UP), ("상위 조정파동", COLOR_MAJOR_DN), ("하위파동", COLOR_MINOR), ("조정/트랩", COLOR_OVAL)], pt, font_size=ELLIOTT_TUNE["BANNER_FONT_SIZE"])
    add_row_banner(fig, "yaxis2", "② 거래량", [("Volume", P["accent"])], "파동 진행 중 거래량 확인")
    fig = apply_smart_annotation_layout(fig, sub, mobile=mobile, reserve_right_rail=True, chart_name="elliott")
    fig = cleanup_old_chart_annotations(
        fig, sub, recent_bars=45,
        keep_keywords=["긴급 매수", "긴급 매도", "현재", "현재가", "파동 현재가", "135ABC", "1·3·5", "A·B·C", "1파", "3파", "5파", "A파", "B파", "C파", "<b>1</b>", "<b>3</b>", "<b>5</b>", "<b>A</b>", "<b>B</b>", "<b>C</b>", "조정파동", "상위파동"]
    )
    return fig

def render_elliott_tab(df, ind, display_name, unit, is_kr, compact_mode, current_price, atr, P, FONT_MONO, esc, fmt_price, st, go, make_subplots, render_section_title, render_report_card, render_info_lines, render_dashboard_cards, render_kpi_cards, render_figure_export_buttons, calc_atr, build_pivot_candidates, filter_pivots_for_krx, detect_local_extrema):

    analysis = analyze_elliott_waves(df, ind, is_kr, current_price, calc_atr, build_pivot_candidates, filter_pivots_for_krx, detect_local_extrema, lookback=300)

    if not analysis.get('available'):
        render_section_title("엘리어트 프랙탈 분석", "파동 구조 자동 식별")
        st.warning("🌊 파동 구조 식별 불가. 조회가 가능한 파동 피벗이 충분하지 않습니다.")
        return

    mc = analysis['multi_cycles']
    cc = analysis['current_cycle']

    render_section_title("프랙탈 구조 파동 요약 (전체 기간)")
    sc = [
        {'icon': '🔄', 'title': '탐지된 사이클', 'value': f"총 {len(mc)}개 식별", 'caption': '135ABC 무한 반복 모델', 'help': '지정된 전체 기간 동안 순환된 파동의 개수입니다.', 'message': '상위파동과 하위파동의 프랙탈 구조 적용 완료', 'status': 'good'},
        {'icon': '📍', 'title': '현재 상위 추세', 'value': '상승 충동파' if cc['is_up'] else '하락 조정파', 'caption': f"시작일: {cc['start_date'].strftime('%Y-%m-%d')}", 'help': '마지막으로 감지된 상위 파동의 방향입니다. 끝단(현재)까지 분석되었습니다.', 'message': '', 'status': 'good' if cc['is_up'] else 'warn'},
        {'icon': '🧩', 'title': '현재 하위 진행', 'value': f"{len(cc['sub_waves'])-1}파동 진행중", 'caption': '세부 추세', 'help': '마지막 상위 파동 내부의 하위 파동 진행 상태입니다.', 'message': '', 'status': 'info'}
    ]
    render_dashboard_cards(sc, cols_per_row=(1 if compact_mode else 3))

    render_section_title("엘리어트 프랙탈 멀티사이클 차트")
    st.info("💡 **지정 기간 100% 반영 & 끝단 연결**: 굵은 선은 상위 파동, 얇은 선은 하위 파동을 의미하며, 분홍색 원형 영역은 조정 및 트랩(Trap) 구간을 나타냅니다. X축 월간 레이블도 촘촘하게 개선되었습니다.")

    fig = render_elliott_chart(df, ind, analysis, display_name, unit, P, FONT_MONO, esc, fmt_price, st, go, make_subplots, mobile=compact_mode)
    render_figure_export_buttons(fig, f"{display_name}_fractal_wave")
    render_draggable_plotly_chart(fig, use_container_width=True)
    render_chart_box_meaning_panel("elliott", expanded=True, technical_lines=[f"현재 파동 편향: {analysis.get('trend_bias', 'N/A')}", f"파동 신뢰도: {analysis.get('confidence', 0):.0f}점", f"현재가: {fmt_price(analysis.get('current_price', current_price))}{unit}"], conclusion="파동 위치를 기준으로 추격/눌림/방어 구간을 구분합니다.")
    st.divider()

    render_section_title("프랙탈 및 조정파동 심층 리포트")
    secs = build_commentary(analysis, unit, fmt_price)
    for sec in secs:
        render_report_card(sec['title'], sec['body'], icon='🌊')


# ═══════════════════════════════════════════════════════════════
# COMPANY ANALYSIS — Fundamental analysis engine
# ═══════════════════════════════════════════════════════════════


"""
🏢 COMPANY ANALYSIS — 전문가용 기업(펀더멘털) 분석 엔진
"""

def _safe(v, default=np.nan):
    try:
        if v is None:
            return default
        f = float(v)
        return f if np.isfinite(f) else default
    except Exception:
        return default

def _as_pct(v):
    f = _safe(v)
    if not np.isfinite(f):
        return np.nan
    return f * 100.0

def fmt_money(x, is_kr=True):
    f = _safe(x)
    if not np.isfinite(f):
        return "N/A"
    sign = "-" if f < 0 else ""
    a = abs(f)
    if is_kr:
        if a >= 1e12: return f"{sign}{a/1e12:,.2f}조원"
        if a >= 1e8: return f"{sign}{a/1e8:,.0f}억원"
        if a >= 1e4: return f"{sign}{a/1e4:,.0f}만원"
        return f"{sign}{a:,.0f}원"
    else:
        if a >= 1e12: return f"{sign}${a/1e12:,.2f}T"
        if a >= 1e9: return f"{sign}${a/1e9:,.2f}B"
        if a >= 1e6: return f"{sign}${a/1e6:,.2f}M"
        return f"{sign}${a:,.0f}"

def fmt_num(x, suffix="", nd=2):
    f = _safe(x)
    if not np.isfinite(f): return "N/A"
    return f"{f:,.{nd}f}{suffix}"

def fmt_pct(x, nd=1, signed=False):
    f = _safe(x)
    if not np.isfinite(f): return "N/A"
    if signed: return f"{f:+.{nd}f}%"
    return f"{f:.{nd}f}%"

def _get_row(df, names):
    if df is None or not isinstance(df, pd.DataFrame) or df.empty:
        return None
    idx_lower = {str(i).strip().lower(): i for i in df.index}
    for nm in names:
        key = nm.strip().lower()
        if key in idx_lower:
            try:
                s = df.loc[idx_lower[key]]
                return s
            except Exception:
                continue
    for nm in names:
        key = nm.strip().lower()
        for low, orig in idx_lower.items():
            if key in low:
                try:
                    return df.loc[orig]
                except Exception:
                    continue
    return None

@st.cache_data(show_spinner=False, ttl=3600)
def fetch_company_fundamentals(symbol: str) -> dict:
    out = {"available": False, "info": {}, "fin": None, "bs": None, "cf": None,
           "currency": "", "fin_currency": ""}
    try:
        tkr = yf.Ticker(symbol)
        info = {}
        try:
            info = tkr.info or {}
        except Exception:
            info = {}
        if not info or len([k for k in info if info.get(k) is not None]) < 3:
            try:
                info = tkr.get_info() or info
            except Exception:
                pass
        fin = None; bs = None; cf = None
        try: fin = tkr.financials
        except Exception: fin = None
        if fin is None or (isinstance(fin, pd.DataFrame) and fin.empty):
            try: fin = tkr.income_stmt
            except Exception: fin = None
        try: bs = tkr.balance_sheet
        except Exception: bs = None
        try: cf = tkr.cashflow
        except Exception: cf = None
        has_info = bool(info) and any(info.get(k) is not None for k in
                                      ["marketCap", "trailingPE", "regularMarketPrice", "currentPrice", "longName"])
        has_fin = isinstance(fin, pd.DataFrame) and not fin.empty
        out.update({
            "available": bool(has_info or has_fin),
            "info": info,
            "fin": fin if isinstance(fin, pd.DataFrame) else None,
            "bs": bs if isinstance(bs, pd.DataFrame) else None,
            "cf": cf if isinstance(cf, pd.DataFrame) else None,
            "currency": str(info.get("currency", "")),
            "fin_currency": str(info.get("financialCurrency", info.get("currency", ""))),
        })
    except Exception as e:
        out["error"] = str(e)
    return out

def _bs_value(bs, names):
    s = _get_row(bs, names)
    if s is None or len(s) == 0: return np.nan
    try: return _safe(s.iloc[0])
    except Exception: return np.nan

def _fin_value(fin, names, col_idx=0):
    s = _get_row(fin, names)
    if s is None or len(s) == 0: return np.nan
    try: return _safe(s.iloc[col_idx])
    except Exception: return np.nan

def extract_metrics(data: dict, current_price: float) -> dict:
    info = data.get("info", {}) or {}
    bs = data.get("bs"); fin = data.get("fin"); cf = data.get("cf")
    m = {}; notes = {}
    m["price"] = _safe(info.get("currentPrice", info.get("regularMarketPrice", current_price)), current_price)
    price = m["price"]
    m["market_cap"] = _safe(info.get("marketCap"))
    m["enterprise_value"] = _safe(info.get("enterpriseValue"))
    m["shares"] = _safe(info.get("sharesOutstanding") or info.get("impliedSharesOutstanding"))
    m["beta"] = _safe(info.get("beta"))
    m["w52_high"] = _safe(info.get("fiftyTwoWeekHigh"))
    m["w52_low"] = _safe(info.get("fiftyTwoWeekLow"))
    m["ma50"] = _safe(info.get("fiftyDayAverage"))
    m["ma200"] = _safe(info.get("twoHundredDayAverage"))
    shares = m["shares"]; mcap = m["market_cap"]
    net_income = _safe(info.get("netIncomeToCommon"))
    if not np.isfinite(net_income):
        net_income = _fin_value(fin, ["Net Income Common Stockholders", "Net Income",
                                      "Net Income From Continuing Operation Net Minority Interest"])
    equity = _bs_value(bs, ["Stockholders Equity", "Common Stock Equity",
                            "Total Equity Gross Minority Interest"])
    total_assets = _bs_value(bs, ["Total Assets"])
    revenue = _safe(info.get("totalRevenue"))
    if not np.isfinite(revenue):
        revenue = _fin_value(fin, ["Total Revenue", "Operating Revenue"])
    op_income = _fin_value(fin, ["Operating Income", "Total Operating Income As Reported", "EBIT"])
    gross_profit = _fin_value(fin, ["Gross Profit"])
    m["net_income"] = net_income; m["equity"] = equity
    per = _safe(info.get("trailingPE"))
    eps = _safe(info.get("trailingEps") or info.get("epsTrailingTwelveMonths"))
    if not np.isfinite(eps) and np.isfinite(net_income) and np.isfinite(shares) and shares > 0:
        eps = net_income / shares; notes["eps"] = "calc"
    if not np.isfinite(per):
        if np.isfinite(mcap) and np.isfinite(net_income) and net_income > 0:
            per = mcap / net_income; notes["per"] = "calc"
        elif np.isfinite(eps) and eps > 0 and np.isfinite(price):
            per = price / eps; notes["per"] = "calc"
    m["per"] = per; m["eps"] = eps
    m["forward_per"] = _safe(info.get("forwardPE"))
    m["forward_eps"] = _safe(info.get("forwardEps") or info.get("epsForward"))
    pbr = _safe(info.get("priceToBook"))
    bvps = _safe(info.get("bookValue"))
    if not np.isfinite(bvps) and np.isfinite(equity) and np.isfinite(shares) and shares > 0:
        bvps = equity / shares; notes["book_value"] = "calc"
    if not np.isfinite(pbr):
        if np.isfinite(mcap) and np.isfinite(equity) and equity > 0:
            pbr = mcap / equity; notes["pbr"] = "calc"
        elif np.isfinite(bvps) and bvps > 0 and np.isfinite(price):
            pbr = price / bvps; notes["pbr"] = "calc"
    m["pbr"] = pbr; m["book_value"] = bvps
    psr = _safe(info.get("priceToSalesTrailing12Months"))
    if not np.isfinite(psr) and np.isfinite(mcap) and np.isfinite(revenue) and revenue > 0:
        psr = mcap / revenue; notes["psr"] = "calc"
    m["psr"] = psr
    m["peg"] = _safe(info.get("pegRatio") or info.get("trailingPegRatio"))
    m["ev_ebitda"] = _safe(info.get("enterpriseToEbitda"))
    m["ev_rev"] = _safe(info.get("enterpriseToRevenue"))
    roe = _as_pct(info.get("returnOnEquity"))
    if not np.isfinite(roe) and np.isfinite(net_income) and np.isfinite(equity) and equity > 0:
        roe = net_income / equity * 100; notes["roe"] = "calc"
    m["roe"] = roe
    roa = _as_pct(info.get("returnOnAssets"))
    if not np.isfinite(roa) and np.isfinite(net_income) and np.isfinite(total_assets) and total_assets > 0:
        roa = net_income / total_assets * 100; notes["roa"] = "calc"
    m["roa"] = roa
    gm = _as_pct(info.get("grossMargins"))
    if not np.isfinite(gm) and np.isfinite(gross_profit) and np.isfinite(revenue) and revenue > 0:
        gm = gross_profit / revenue * 100; notes["gross_margin"] = "calc"
    m["gross_margin"] = gm
    opm = _as_pct(info.get("operatingMargins"))
    if not np.isfinite(opm) and np.isfinite(op_income) and np.isfinite(revenue) and revenue > 0:
        opm = op_income / revenue * 100; notes["op_margin"] = "calc"
    m["op_margin"] = opm
    nm = _as_pct(info.get("profitMargins"))
    if not np.isfinite(nm) and np.isfinite(net_income) and np.isfinite(revenue) and revenue > 0:
        nm = net_income / revenue * 100; notes["net_margin"] = "calc"
    m["net_margin"] = nm
    m["ebitda_margin"] = _as_pct(info.get("ebitdaMargins"))
    rg = np.nan
    r0 = _fin_value(fin, ["Total Revenue", "Operating Revenue"], 0)
    r1 = _fin_value(fin, ["Total Revenue", "Operating Revenue"], 1)
    if np.isfinite(r0) and np.isfinite(r1) and r1 > 0:
        rg = (r0 / r1 - 1) * 100; notes["rev_growth"] = "calc"
    else:
        rg = _as_pct(info.get("revenueGrowth"))
    m["rev_growth"] = rg
    eg = np.nan
    n0 = _fin_value(fin, ["Net Income Common Stockholders", "Net Income"], 0)
    n1 = _fin_value(fin, ["Net Income Common Stockholders", "Net Income"], 1)
    if np.isfinite(n0) and np.isfinite(n1) and n1 > 0:
        eg = (n0 / n1 - 1) * 100; notes["earn_growth"] = "calc"
    else:
        eg = _as_pct(info.get("earningsGrowth"))
    m["earn_growth"] = eg
    m["earn_q_growth"] = _as_pct(info.get("earningsQuarterlyGrowth"))
    de = _safe(info.get("debtToEquity"))
    total_debt = _safe(info.get("totalDebt"))
    if not np.isfinite(total_debt):
        total_debt = _bs_value(bs, ["Total Debt"])
    total_liab = _bs_value(bs, ["Total Liabilities Net Minority Interest",
                                "Total Liabilities", "Total Liab"])
    de_final = np.nan
    if np.isfinite(total_liab) and np.isfinite(equity) and equity > 0:
        de_final = total_liab / equity * 100; notes["debt_to_equity"] = "calc(부채총계)"
    elif np.isfinite(total_debt) and np.isfinite(equity) and equity > 0:
        de_final = total_debt / equity * 100; notes["debt_to_equity"] = "calc(총차입금)"
    elif np.isfinite(de):
        de_final = de * 100 if de < 5 else de
    m["debt_to_equity"] = de_final
    m["current_ratio"] = _safe(info.get("currentRatio"))
    m["quick_ratio"] = _safe(info.get("quickRatio"))
    m["total_cash"] = _safe(info.get("totalCash")) if np.isfinite(_safe(info.get("totalCash"))) else _bs_value(bs, ["Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments"])
    m["total_debt"] = total_debt
    m["total_revenue"] = revenue
    m["ebitda"] = _safe(info.get("ebitda")) if np.isfinite(_safe(info.get("ebitda"))) else _fin_value(fin, ["EBITDA", "Normalized EBITDA"])
    m["fcf"] = _safe(info.get("freeCashflow")) if np.isfinite(_safe(info.get("freeCashflow"))) else _fin_value(cf, ["Free Cash Flow"])
    m["op_cf"] = _safe(info.get("operatingCashflow")) if np.isfinite(_safe(info.get("operatingCashflow"))) else _fin_value(cf, ["Operating Cash Flow", "Cash Flow From Continuing Operating Activities"])
    dy = _safe(info.get("dividendYield"))
    div_rate = _safe(info.get("dividendRate") or info.get("trailingAnnualDividendRate"))
    dy_calc = np.nan
    if np.isfinite(div_rate) and np.isfinite(price) and price > 0:
        dy_calc = div_rate / price * 100
    if not np.isfinite(dy):
        dy = dy_calc
        if np.isfinite(dy): notes["div_yield"] = "calc"
    else:
        if np.isfinite(dy_calc) and (dy > 40 or (dy_calc > 0 and abs(dy - dy_calc) / dy_calc > 3)):
            dy = dy_calc; notes["div_yield"] = "calc"
    m["div_yield"] = dy
    m["div_rate"] = div_rate
    m["payout"] = _as_pct(info.get("payoutRatio"))
    m["div_5y_avg"] = _safe(info.get("fiveYearAvgDividendYield"))
    m["held_insiders"] = _as_pct(info.get("heldPercentInsiders"))
    m["held_inst"] = _as_pct(info.get("heldPercentInstitutions"))
    m["reco_key"] = str(info.get("recommendationKey", "none"))
    m["reco_mean"] = _safe(info.get("recommendationMean"))
    m["n_analysts"] = _safe(info.get("numberOfAnalystOpinions"))
    m["target_mean"] = _safe(info.get("targetMeanPrice"))
    m["target_high"] = _safe(info.get("targetHighPrice"))
    m["target_low"] = _safe(info.get("targetLowPrice"))
    m["target_median"] = _safe(info.get("targetMedianPrice"))
    m["_notes"] = notes
    return m

def _score_lower_better(v, good, bad):
    if not np.isfinite(v): return None
    if v <= 0: return 40.0
    if v <= good: return 100.0
    if v >= bad: return 10.0
    return float(100 - (v - good) / (bad - good) * 90)

def _score_higher_better(v, bad, good):
    if not np.isfinite(v): return None
    if v <= bad: return 10.0
    if v >= good: return 100.0
    return float(10 + (v - bad) / (good - bad) * 90)

def _avg(vals):
    xs = [x for x in vals if x is not None and np.isfinite(x)]
    return float(np.mean(xs)) if xs else np.nan

def compute_fundamental_scores(m: dict) -> dict:
    val = _avg([_score_lower_better(m["per"], 10, 40), _score_lower_better(m["pbr"], 1.0, 6.0),
                _score_lower_better(m["psr"], 1.0, 10.0), _score_lower_better(m["peg"], 1.0, 3.0),
                _score_lower_better(m["ev_ebitda"], 8, 25)])
    prof = _avg([_score_higher_better(m["roe"], 5, 20), _score_higher_better(m["roa"], 2, 12),
                 _score_higher_better(m["op_margin"], 3, 25), _score_higher_better(m["net_margin"], 2, 20),
                 _score_higher_better(m["gross_margin"], 15, 50)])
    grow = _avg([_score_higher_better(m["rev_growth"], -5, 25), _score_higher_better(m["earn_growth"], -10, 30),
                 _score_higher_better(m["earn_q_growth"], -10, 30)])
    stab = _avg([_score_lower_better(m["debt_to_equity"], 50, 250),
                 _score_higher_better(m["current_ratio"], 1.0, 2.5),
                 _score_higher_better(m["quick_ratio"], 0.7, 2.0)])
    div = _avg([_score_higher_better(m["div_yield"], 0.5, 5.0),
                (None if not np.isfinite(m["payout"]) else (
                    100.0 if 25 <= m["payout"] <= 60 else
                    70.0 if 10 <= m["payout"] < 25 or 60 < m["payout"] <= 80 else 35.0))])
    parts = {"밸류에이션": val, "수익성": prof, "성장성": grow, "안정성": stab, "배당": div}
    weights = {"밸류에이션": 0.25, "수익성": 0.30, "성장성": 0.20, "안정성": 0.15, "배당": 0.10}
    num, den = 0.0, 0.0
    for k, w in weights.items():
        if parts[k] is not None and np.isfinite(parts[k]):
            num += parts[k] * w; den += w
    total = float(num / den) if den > 0 else np.nan
    if not np.isfinite(total): grade, eng, desc = "평가불가", "N/A", "공시 데이터가 부족해 펀더멘털 종합 평가가 어렵습니다."
    elif total >= 80: grade, eng, desc = "최우량", "A+", "밸류·수익성·재무가 두루 탄탄한 우량 펀더멘털입니다."
    elif total >= 70: grade, eng, desc = "우량", "A", "전반적으로 양호한 펀더멘털을 보유했습니다."
    elif total >= 60: grade, eng, desc = "양호", "B", "준수한 편이나 일부 항목은 점검이 필요합니다."
    elif total >= 50: grade, eng, desc = "보통", "C", "강점과 약점이 혼재합니다."
    elif total >= 40: grade, eng, desc = "주의", "D", "여러 지표가 평균 이하입니다."
    else: grade, eng, desc = "취약", "E", "펀더멘털이 전반적으로 약합니다."
    return {"parts": parts, "total": total, "grade": grade, "eng": eng, "desc": desc}

def _interp_per(v):
    if not np.isfinite(v): return "데이터 없음", "info"
    if v <= 0: return "적자 또는 음수 EPS로 PER 의미가 낮습니다.", "warn"
    if v < 10: return "이익 대비 주가가 낮은 편(저평가 가능).", "good"
    if v < 25: return "시장 평균 수준의 밸류에이션입니다.", "info"
    if v < 40: return "다소 고평가 구간.", "warn"
    return "상당히 고평가 구간.", "bad"

def _interp_pbr(v):
    if not np.isfinite(v): return "데이터 없음", "info"
    if v < 1: return "순자산보다 시총이 낮음(저평가 신호).", "good"
    if v < 3: return "적정~보통 수준.", "info"
    if v < 6: return "자산 대비 다소 비싼 편.", "warn"
    return "자산 대비 매우 높은 평가.", "bad"

def _interp_roe(v):
    if not np.isfinite(v): return "데이터 없음", "info"
    if v >= 20: return "자기자본 대비 이익창출력이 매우 우수합니다.", "good"
    if v >= 10: return "양호한 자본효율성입니다.", "good"
    if v >= 5: return "보통 수준의 수익성입니다.", "info"
    if v >= 0: return "수익성이 낮은 편입니다.", "warn"
    return "자기자본 손실(적자) 상태입니다.", "bad"

def _interp_growth(v):
    if not np.isfinite(v): return "데이터 없음", "info"
    if v >= 20: return "고성장 구간입니다.", "good"
    if v >= 5: return "안정적 성장세입니다.", "good"
    if v >= 0: return "저성장 또는 정체 구간입니다.", "warn"
    return "역성장(감소) 구간입니다.", "bad"

def _interp_de(v):
    if not np.isfinite(v): return "데이터 없음", "info"
    if v < 50: return "부채 부담이 낮아 재무가 매우 안정적입니다.", "good"
    if v < 100: return "부채비율이 양호한 수준입니다.", "good"
    if v < 200: return "부채비율이 다소 높습니다.", "warn"
    return "부채비율이 높아 재무 리스크에 유의해야 합니다.", "bad"

_RECO_KR = {
    "strong_buy": ("적극 매수", "good"), "buy": ("매수", "good"),
    "outperform": ("시장수익 상회", "good"), "hold": ("중립(보유)", "warn"),
    "neutral": ("중립", "warn"), "underperform": ("시장수익 하회", "bad"),
    "sell": ("매도", "bad"), "strong_sell": ("적극 매도", "bad"), "none": ("의견 없음", "info"),
}

def _financial_trend_chart(data, is_kr, P, FONT_MONO):
    # 초보자 안내: 연간 실적(매출/영업이익/순이익) 막대 차트입니다.
    # - marker_color: 막대 색상
    # - barmode='group': 막대를 나란히 표시
    # - height, margin, title 배너를 바꾸면 카드형 차트 느낌이 달라집니다.
    fin = data.get("fin")
    if fin is None or not isinstance(fin, pd.DataFrame) or fin.empty: return None
    rev = _get_row(fin, ["Total Revenue", "TotalRevenue", "Revenue", "Operating Revenue"])
    op = _get_row(fin, ["Operating Income", "OperatingIncome", "Operating Income Loss"])
    ni = _get_row(fin, ["Net Income", "NetIncome", "Net Income Common Stockholders"])
    if rev is None and ni is None: return None
    cols = list(fin.columns)[:4][::-1]
    years = [str(pd.Timestamp(c).year) if not isinstance(c, str) else str(c)[:4] for c in cols]
    def series_vals(s):
        if s is None: return [np.nan] * len(cols)
        return [_safe(s.get(c)) for c in cols]
    unit_div = 1e8 if is_kr else 1e9
    unit_lbl = "억원" if is_kr else "B$"
    rev_v = [x / unit_div if np.isfinite(x) else None for x in series_vals(rev)]
    op_v = [x / unit_div if np.isfinite(x) else None for x in series_vals(op)]
    ni_v = [x / unit_div if np.isfinite(x) else None for x in series_vals(ni)]
    fig = go.Figure()
    fig.add_trace(go.Bar(name="매출", x=years, y=rev_v, marker_color=P["accent"],
                         hovertemplate="매출: %{y:,.0f}" + unit_lbl + "<extra></extra>"))
    fig.add_trace(go.Bar(name="영업이익", x=years, y=op_v, marker_color=P["up"],
                         hovertemplate="영업이익: %{y:,.0f}" + unit_lbl + "<extra></extra>"))
    fig.add_trace(go.Bar(name="순이익", x=years, y=ni_v, marker_color=P["warn"],
                         hovertemplate="순이익: %{y:,.0f}" + unit_lbl + "<extra></extra>"))
    try:
        _last_year = years[-1]
        _last_rev = rev_v[-1] if rev_v else None
        _last_ni = ni_v[-1] if ni_v else None
        _msg = "흑자 기반" if (_last_ni is not None and np.isfinite(_last_ni) and _last_ni > 0) else "이익 안정성 점검"
        if _last_rev is not None and np.isfinite(_last_rev):
            # [CHART_TITLE_SEARCH: 기업 펀더멘털 분석 / 연간 실적 추이] 아래 [BOXPOS_055] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
            # [BOXPOS_055_FUNDAMENTAL__financial_trend_chart] 기업분석: 최근 실적 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
            fig.add_annotation(x=_last_year, y=_last_rev, text=f"📍 최근 실적<br>{_msg}", showarrow=True, arrowhead=2, ax=35, ay=-45, font=dict(size=10, color=P["accent"], family=FONT_MONO), bgcolor="rgba(5,9,17,0.92)", bordercolor=P["accent"], borderwidth=1)
    except Exception:
        pass
    # 연간 실적 막대 차트 스타일
    fig.update_layout(template="plotly_dark", height=380, barmode="group",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor=P["bg_panel"],
                      font=dict(color=P["txt"], family=FONT_MONO, size=12),
                      margin=dict(l=10, r=10, t=30, b=10),
                      title=None,
                      yaxis=dict(gridcolor="rgba(255,255,255,0.08)"))
    fig = add_figure_banner(fig, f"연간 실적 추이 (단위: {unit_lbl})", [("매출", P['accent']), ("영업이익", P['up']), ("순이익", P['warn'])], note='최근 4개 연도 성장성과 이익 체력 비교', y=1.02)
    return fig

def _radar_chart(scores, P, FONT_MONO):
    # 초보자 안내: 레이더 차트입니다.
    # - fillcolor: 내부 채우기 색
    # - line color/width: 외곽선 색과 굵기
    # - radialaxis / angularaxis: 눈금/축 글자 스타일
    parts = scores["parts"]
    cats = list(parts.keys())
    vals = [parts[c] if (parts[c] is not None and np.isfinite(parts[c])) else 0 for c in cats]
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=vals + [vals[0]], theta=cats + [cats[0]], fill="toself",
                                  fillcolor="rgba(99,179,237,0.16)", line=dict(color=P["accent"], width=2),
                                  marker=dict(color=P["accent"], size=6),
                                  hovertemplate="%{theta}: %{r:.0f}점<extra></extra>"))
    _avg = float(np.nanmean(vals)) if vals else 0.0
    # [CHART_TITLE_SEARCH: 기업 펀더멘털 분석 / 5대 영역 종합 진단] 아래 [BOXPOS_056] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
    # [BOXPOS_056_FUNDAMENTAL__radar_chart] 기업분석: 밸류에이션 점수 박스 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
    fig.add_annotation(x=0.5, y=1.06, xref="paper", yref="paper", showarrow=False, text=f"<b>📍 현재 밸류에이션 점수 {_avg:.0f}</b><br><span style='font-size:10px'>고평가·저평가·재무질 동시 확인</span>", font=dict(size=11, color=P["accent"], family=FONT_MONO), bgcolor="rgba(5,9,17,0.90)", bordercolor=P["accent"], borderwidth=1)
    fig.update_layout(polar=dict(bgcolor="rgba(0,0,0,0)",
                                  radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(255,255,255,0.10)", tickfont=dict(color=P["txt2"], size=10)),
                                  angularaxis=dict(tickfont=dict(color=P["txt"], size=12, family=FONT_MONO))),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      height=385, margin=dict(l=30, r=30, t=60, b=30), showlegend=False,
                      font=dict(color=P["txt"], family=FONT_MONO))
    return fig

def _price_range_chart(m, current_price, P, FONT_MONO, unit):
    # 초보자 안내: 52주 가격 밴드 위치 차트입니다.
    # - x 범위는 0~100% 개념
    # - marker size를 키우면 현재가 다이아몬드가 커집니다.
    # - title이나 배너 문구를 바꾸기 쉬운 차트입니다.
    lo, hi = m["w52_low"], m["w52_high"]
    if not (np.isfinite(lo) and np.isfinite(hi)) or hi <= lo: return None
    pos = (current_price - lo) / (hi - lo) * 100
    pos = float(np.clip(pos, 0, 100))
    fig = go.Figure()
    fig.add_trace(go.Bar(x=[100], y=["52주"], orientation="h", marker_color="rgba(99,179,237,0.18)", showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=[pos], y=["52주"], mode="markers",
                             marker=dict(symbol="diamond", size=18, color=P["accent"], line=dict(color="#fff", width=1.5)),
                             showlegend=False, hovertemplate=f"현재가 위치: {pos:.0f}%<extra></extra>"))
    # [CHART_TITLE_SEARCH: 기업 펀더멘털 분석 / 핵심 투자지표 / 52주 범위] 아래 [BOXPOS_057] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
    # [BOXPOS_057_FUNDAMENTAL__price_range_chart] 기업분석 52주 범위: 저점 라벨 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
    fig.add_annotation(x=0, y="52주", text=f"저 {lo:,.0f}{unit}", showarrow=False, xanchor="left", yshift=22, font=dict(size=10, color=P["up"]))
    # [CHART_TITLE_SEARCH: 기업 펀더멘털 분석 / 핵심 투자지표 / 52주 범위] 아래 [BOXPOS_058] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
    # [BOXPOS_058_FUNDAMENTAL__price_range_chart] 기업분석 52주 범위: 고점 라벨 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
    fig.add_annotation(x=100, y="52주", text=f"고 {hi:,.0f}{unit}", showarrow=False, xanchor="right", yshift=22, font=dict(size=10, color=P["dn"]))
    _zone = "상단 과열권" if pos >= 80 else "하단 저평가/반등권" if pos <= 25 else "중립권"
    # [CHART_TITLE_SEARCH: 기업 펀더멘털 분석 / 핵심 투자지표 / 52주 범위] 아래 [BOXPOS_059] 박스/풍선 위치 코드입니다. 이 차트 제목으로 검색하면 바로 찾을 수 있습니다.
    # [BOXPOS_059_FUNDAMENTAL__price_range_chart] 기업분석 52주 범위: 현재 위치 풍선 | 위치수정: x/y(기준좌표), ax/ay(화살표 박스 픽셀오프셋), xshift/yshift, xanchor/yanchor를 조정. xref/yref="paper"는 0~1 화면비율, xref/yref="x/y"는 날짜·가격/지표값입니다.
    fig.add_annotation(x=pos, y="52주", text=f"📍 현재 {pos:.0f}%<br>{_zone}", showarrow=True, arrowhead=2, ax=0, ay=-38, font=dict(size=10, color=P["accent"], family=FONT_MONO), bgcolor="rgba(5,9,17,0.92)", bordercolor=P["accent"], borderwidth=1)
    # 52주 가격 밴드 차트 스타일
    fig.update_layout(template="plotly_dark", height=160, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor=P["bg_panel"],
                      font=dict(color=P["txt"], family=FONT_MONO), margin=dict(l=10, r=10, t=20, b=10),
                      title=None,
                      xaxis=dict(range=[-2, 102], showgrid=False, showticklabels=False), yaxis=dict(showgrid=False))
    fig = add_figure_banner(fig, f"52주 가격 밴드 내 현재가 위치 ({pos:.0f}%)", [("현재가", P['accent']), ("52주 저점", P['up']), ("52주 고점", P['dn'])], note=f'현재 구간: {_zone}', y=1.08, title_max_chars=34, note_max_chars=26)
    return fig



# ──────────────────────────────────────────────────────────────
# COMPANY VALUE / PEER COMPARISON — Current & Future enterprise value
# ──────────────────────────────────────────────────────────────
KOREAN_PEER_MAP_BY_SYMBOL = {
    "005930.KS": ["000660.KS", "066570.KS", "005935.KS", "034220.KS"],
    "000660.KS": ["005930.KS", "402340.KS", "036930.KQ", "058470.KQ"],
    "035420.KS": ["035720.KS", "036570.KS", "251270.KS", "041510.KQ"],
    "035720.KS": ["035420.KS", "323410.KS", "112040.KQ", "041510.KQ"],
    "005380.KS": ["000270.KS", "012330.KS", "161390.KS", "011210.KS"],
    "000270.KS": ["005380.KS", "012330.KS", "161390.KS", "011210.KS"],
    "207940.KS": ["068270.KS", "326030.KS", "128940.KS", "145020.KQ"],
    "068270.KS": ["207940.KS", "091990.KQ", "326030.KS", "145020.KQ"],
    "005490.KS": ["004020.KS", "010130.KS", "001230.KS", "016380.KS"],
    "105560.KS": ["055550.KS", "086790.KS", "316140.KS", "024110.KS"],
    "055550.KS": ["105560.KS", "086790.KS", "316140.KS", "024110.KS"],
    "086790.KS": ["105560.KS", "055550.KS", "316140.KS", "024110.KS"],
    "017670.KS": ["030200.KS", "032640.KS", "036460.KS"],
    "030200.KS": ["017670.KS", "032640.KS", "036460.KS"],
}
KOREAN_PEER_FALLBACK_BY_SECTOR = {
    "Technology": ["005930.KS", "000660.KS", "066570.KS", "035720.KS"],
    "Communication Services": ["035420.KS", "035720.KS", "017670.KS", "030200.KS"],
    "Consumer Cyclical": ["005380.KS", "000270.KS", "012330.KS", "161390.KS"],
    "Healthcare": ["207940.KS", "068270.KS", "326030.KS", "145020.KQ"],
    "Financial Services": ["105560.KS", "055550.KS", "086790.KS", "316140.KS"],
    "Basic Materials": ["005490.KS", "004020.KS", "010130.KS", "001230.KS"],
    "Industrials": ["012450.KS", "047810.KS", "329180.KS", "009540.KS"],
}

def infer_domestic_peers(symbol: str, info: dict, max_peers: int = 6) -> List[str]:
    sym = str(symbol).upper().strip()
    if sym in KOREAN_PEER_MAP_BY_SYMBOL:
        return [x for x in KOREAN_PEER_MAP_BY_SYMBOL[sym] if x != sym][:max_peers]
    sector = str((info or {}).get("sector", ""))
    peers = KOREAN_PEER_FALLBACK_BY_SECTOR.get(sector, [])
    return [x for x in peers if x != sym][:max_peers]

@st.cache_data(show_spinner=False, ttl=6 * 3600)
def fetch_competitor_snapshot(tickers: Tuple[str, ...]) -> pd.DataFrame:
    """경쟁사 핵심 밸류에이션 스냅샷.

    국내 .KS/.KQ 종목은 Yahoo info에서 PER/PBR이 비는 경우가 많아,
    fetch_company_fundamentals + extract_metrics로 재무제표 기반 보정 계산을 수행합니다.
    """
    rows = []
    for tk in tickers:
        try:
            data = fetch_company_fundamentals(tk)
            info = data.get("info", {}) if isinstance(data, dict) else {}
            raw_price = _safe(info.get("currentPrice", info.get("regularMarketPrice")))
            m = extract_metrics(data, raw_price if np.isfinite(raw_price) else np.nan) if data.get("available") else {}
            rows.append({
                "Ticker": tk,
                "기업명": info.get("shortName") or info.get("longName") or tk,
                "섹터": info.get("sector", ""),
                "산업": info.get("industry", ""),
                "시가총액": _safe(m.get("market_cap", info.get("marketCap"))),
                "EV": _safe(m.get("enterprise_value", info.get("enterpriseValue"))),
                "PER": _safe(m.get("per", info.get("trailingPE"))),
                "Forward PER": _safe(m.get("forward_per", info.get("forwardPE"))),
                "PBR": _safe(m.get("pbr", info.get("priceToBook"))),
                "PSR": _safe(m.get("psr", info.get("priceToSalesTrailing12Months"))),
                "EV/EBITDA": _safe(m.get("ev_ebitda", info.get("enterpriseToEbitda"))),
                "ROE(%)": _safe(m.get("roe")),
                "영업이익률(%)": _safe(m.get("op_margin")),
                "매출성장률(%)": _safe(m.get("rev_growth")),
            })
        except Exception:
            continue
    return pd.DataFrame(rows)

def _median_col(df: pd.DataFrame, col: str, min_n: int = 2):
    if df is None or df.empty or col not in df.columns:
        return np.nan
    xs = pd.to_numeric(df[col], errors="coerce")
    xs = xs[(xs > 0) & np.isfinite(xs)]
    return float(xs.median()) if len(xs) >= min_n else np.nan

def compute_company_value_projection(m: dict, domestic_df: pd.DataFrame, overseas_df: pd.DataFrame, is_kr: bool) -> Dict:
    price = _safe(m.get("price")); shares = _safe(m.get("shares")); mcap = _safe(m.get("market_cap"))
    debt = _safe(m.get("total_debt"), 0.0); cash = _safe(m.get("total_cash"), 0.0)
    ev = _safe(m.get("enterprise_value")); revenue = _safe(m.get("total_revenue")); ebitda = _safe(m.get("ebitda")); fcf = _safe(m.get("fcf"))
    eps = _safe(m.get("eps")); fwd_eps = _safe(m.get("forward_eps"))
    if not np.isfinite(mcap) and np.isfinite(price) and np.isfinite(shares): mcap = price * shares
    net_debt = (debt if np.isfinite(debt) else 0) - (cash if np.isfinite(cash) else 0)
    if not np.isfinite(ev) and np.isfinite(mcap): ev = mcap + net_debt
    all_peers = pd.concat([domestic_df if isinstance(domestic_df, pd.DataFrame) else pd.DataFrame(), overseas_df if isinstance(overseas_df, pd.DataFrame) else pd.DataFrame()], ignore_index=True)
    peer_per = _median_col(all_peers, "Forward PER")
    if not np.isfinite(peer_per): peer_per = _median_col(all_peers, "PER")
    peer_ev_ebitda = _median_col(all_peers, "EV/EBITDA"); peer_psr = _median_col(all_peers, "PSR")
    growths = [safe_float(m.get(k), np.nan)/100 for k in ["rev_growth", "earn_growth", "earn_q_growth"] if np.isfinite(safe_float(m.get(k), np.nan))]
    peer_growth = _median_col(all_peers, "매출성장률(%)", min_n=1)
    if np.isfinite(peer_growth): growths.append(peer_growth/100)
    growth = float(np.clip(np.nanmedian(growths) if growths else 0.04, -0.05, 0.16))
    discount = 0.095 if is_kr else 0.085; terminal_g = 0.020 if is_kr else 0.025
    cur_prices, cur_reasons = [], []
    if np.isfinite(eps) and eps > 0 and np.isfinite(peer_per): cur_prices.append(eps*peer_per); cur_reasons.append(f"EPS×Peer PER {peer_per:.1f}")
    if np.isfinite(revenue) and revenue > 0 and np.isfinite(shares) and shares > 0 and np.isfinite(peer_psr): cur_prices.append((revenue/shares)*peer_psr); cur_reasons.append(f"SPS×Peer PSR {peer_psr:.1f}")
    if np.isfinite(ebitda) and ebitda > 0 and np.isfinite(shares) and shares > 0 and np.isfinite(peer_ev_ebitda):
        eq = ebitda*peer_ev_ebitda-net_debt
        if eq > 0: cur_prices.append(eq/shares); cur_reasons.append(f"EBITDA×Peer EV/EBITDA {peer_ev_ebitda:.1f}")
    current_fair = float(np.nanmean(cur_prices)) if cur_prices else np.nan
    fut_prices, fut_reasons = [], []
    base_eps = fwd_eps if np.isfinite(fwd_eps) and fwd_eps > 0 else eps
    if np.isfinite(base_eps) and base_eps > 0 and np.isfinite(peer_per): fut_prices.append(base_eps*((1+growth)**3)*peer_per); fut_reasons.append("3년 EPS 성장×Peer PER")
    if np.isfinite(ebitda) and ebitda > 0 and np.isfinite(peer_ev_ebitda) and np.isfinite(shares) and shares > 0:
        eq = ebitda*((1+growth)**3)*peer_ev_ebitda-net_debt
        if eq > 0: fut_prices.append(eq/shares); fut_reasons.append("3년 EBITDA 성장×Peer EV/EBITDA")
    if np.isfinite(fcf) and fcf > 0 and np.isfinite(shares) and shares > 0 and discount > terminal_g:
        pv=0.0; f=fcf
        for y in range(1,6):
            f *= (1+growth); pv += f/((1+discount)**y)
        tv = f*(1+terminal_g)/(discount-terminal_g); eq = pv + tv/((1+discount)**5) - net_debt
        if eq > 0: fut_prices.append(eq/shares); fut_reasons.append("FCF DCF")
    future_fair = float(np.nanmean(fut_prices)) if fut_prices else np.nan
    return {"market_cap": mcap, "enterprise_value": ev, "net_debt": net_debt, "current_fair_price": current_fair, "future_fair_price": future_fair, "growth": growth, "discount": discount, "terminal_g": terminal_g, "peer_per": peer_per, "peer_ev_ebitda": peer_ev_ebitda, "peer_psr": peer_psr, "current_reasons": cur_reasons, "future_reasons": fut_reasons, "upside_current": (current_fair/price-1)*100 if np.isfinite(current_fair) and np.isfinite(price) and price>0 else np.nan, "upside_future": (future_fair/price-1)*100 if np.isfinite(future_fair) and np.isfinite(price) and price>0 else np.nan}

def render_company_value_and_peer_section(symbol: str, info: dict, m: dict, display_name: str, is_kr: bool, unit: str, P, FONT_MONO, fmt_price, abbreviate_num, render_section_title, render_dashboard_cards, render_info_lines, compact_mode=False):
    render_section_title("⑥ 현재/미래 기업가치 & 경쟁사 비교", "EV·시가총액·Peer Multiple·DCF를 결합해 현재 기업가치와 미래 기업가치를 추정하고, 국내/해외 경쟁사와 비교합니다.")
    domestic_peers = infer_domestic_peers(symbol, info)
    overseas_peers = infer_overseas_peers(symbol, info) if 'infer_overseas_peers' in globals() else []
    with st.spinner("국내/해외 경쟁사 밸류에이션 수집 중..."):
        domestic_df = fetch_competitor_snapshot(tuple(domestic_peers)) if domestic_peers else pd.DataFrame()
        overseas_df = fetch_peer_snapshot(tuple(overseas_peers)) if overseas_peers and 'fetch_peer_snapshot' in globals() else pd.DataFrame()

    # Peer의 기업명/섹터/산업 정보가 누락되는 경우 현재 조회 기업의 분류로 보정 표시합니다.
    parent_sector = str(info.get("sector", "") or "동일 섹터 추정")
    parent_industry = str(info.get("industry", "") or "동일 산업 추정")
    for _df in [domestic_df, overseas_df]:
        if isinstance(_df, pd.DataFrame) and not _df.empty:
            for _col, _fallback in [("기업명", None), ("섹터", parent_sector), ("산업", parent_industry)]:
                if _col not in _df.columns:
                    _df[_col] = _fallback if _fallback is not None else "N/A"
                else:
                    _df[_col] = _df[_col].replace([None, "", "nan", "None"], np.nan)
                    _df[_col] = _df[_col].fillna(_fallback if _fallback is not None else _df.get("Ticker", "N/A"))
    val = compute_company_value_projection(m, domestic_df, overseas_df, is_kr)
    cur_status = "good" if np.isfinite(val["upside_current"]) and val["upside_current"] >= 15 else "warn" if np.isfinite(val["upside_current"]) and val["upside_current"] >= -10 else "bad" if np.isfinite(val["upside_current"]) else "info"
    fut_status = "good" if np.isfinite(val["upside_future"]) and val["upside_future"] >= 25 else "warn" if np.isfinite(val["upside_future"]) and val["upside_future"] >= -5 else "bad" if np.isfinite(val["upside_future"]) else "info"
    render_dashboard_cards([
        {"icon": "🏢", "title": "현재 시장 기업가치", "value": fmt_money(val["enterprise_value"], is_kr), "caption": f"시총 {fmt_money(val['market_cap'], is_kr)} / 순차입금 {fmt_money(val['net_debt'], is_kr)}", "help": "EV = 시가총액 + 순차입금", "status": "info"},
        {"icon": "💎", "title": "현재 적정 주가", "value": f"{fmt_price(val['current_fair_price'])}{unit}" if np.isfinite(val["current_fair_price"]) else "N/A", "caption": f"현재가 대비 {val['upside_current']:+.1f}%" if np.isfinite(val["upside_current"]) else "상승여력 N/A", "message": ", ".join(val.get("current_reasons", [])[:2]), "status": cur_status},
        {"icon": "🔮", "title": "미래 적정 주가", "value": f"{fmt_price(val['future_fair_price'])}{unit}" if np.isfinite(val["future_fair_price"]) else "N/A", "caption": f"3년 성장가정 {val['growth']*100:.1f}% / 현재가 대비 {val['upside_future']:+.1f}%" if np.isfinite(val["upside_future"]) else f"3년 성장가정 {val['growth']*100:.1f}%", "message": ", ".join(val.get("future_reasons", [])[:2]), "status": fut_status},
        {"icon": "🌐", "title": "Peer 중앙 배수", "value": f"PER {val['peer_per']:.1f}" if np.isfinite(val["peer_per"]) else "PER N/A", "caption": f"EV/EBITDA {val['peer_ev_ebitda']:.1f} / PSR {val['peer_psr']:.1f}" if np.isfinite(val["peer_ev_ebitda"]) else "EV/EBITDA N/A", "status": "info"},
    ], cols_per_row=(1 if compact_mode else 4))
    render_info_lines("기업가치 해석", [
        f"현재 시장 EV는 {fmt_money(val['enterprise_value'], is_kr)}입니다.",
        f"경쟁사 배수 기반 현재 적정 주가는 {fmt_price(val['current_fair_price'])}{unit}입니다." if np.isfinite(val["current_fair_price"]) else "현재 적정 주가 산출 데이터가 부족합니다.",
        f"미래 적정 주가는 3년 성장률 {val['growth']*100:.1f}%를 가정해 {fmt_price(val['future_fair_price'])}{unit}로 계산됩니다." if np.isfinite(val["future_fair_price"]) else "미래 적정 주가 산출 데이터가 부족합니다.",
        "국내/해외 Peer는 산업 구조와 성장률 차이를 감안해 참고용으로 해석해야 합니다.",
    ], icon="🧭")
    def format_peer(df):
        if df is None or df.empty:
            return pd.DataFrame()
        out = df.copy()
        # 시가총액 기준 내림차순 정렬: 큰 회사 → 작은 회사
        if "시가총액" in out.columns:
            out["_mcap_raw"] = pd.to_numeric(out["시가총액"], errors="coerce")
            out = out.sort_values("_mcap_raw", ascending=False, na_position="last").reset_index(drop=True)
        else:
            out["_mcap_raw"] = np.nan

        fx_krw_usd = 1380.0  # 표시용 환율 가정. 정밀 환산보다 비교 가독성이 목적.
        def is_kr_ticker(tk):
            t = str(tk).upper()
            return t.endswith(".KS") or t.endswith(".KQ")
        def fmt_dual_cap(v, tk):
            f = _safe(v)
            if not np.isfinite(f) or f <= 0:
                return "자료없음"
            if is_kr_ticker(tk):
                krw_eok = f / 1e8
                usd_eok = (f / fx_krw_usd) / 1e8
            else:
                usd_eok = f / 1e8
                krw_eok = (f * fx_krw_usd) / 1e8
            return f"{krw_eok:,.0f}억원({usd_eok:,.0f}억불)"
        def fmt_ratio(x, kind="ratio", roe=None):
            f = _safe(x)
            if np.isfinite(f) and f > 0:
                return f"{f:.2f}"
            if kind == "per":
                r = _safe(roe)
                if np.isfinite(r) and r < 0:
                    return "적자"
                return "이익없음/자료없음"
            if kind == "forward":
                return "추정없음"
            if kind == "ev_ebitda":
                return "EBITDA없음/자료없음"
            return "자료없음"
        if "Ticker" not in out.columns:
            out["Ticker"] = ""
        if "시가총액" in out.columns:
            out["시가총액"] = [fmt_dual_cap(v, tk) for v, tk in zip(out["시가총액"], out["Ticker"])]
        if "EV" in out.columns:
            out["EV"] = [fmt_dual_cap(v, tk) for v, tk in zip(out["EV"], out["Ticker"])]
        if "PER" in out.columns:
            roe_series = out["ROE(%)"] if "ROE(%)" in out.columns else pd.Series([np.nan]*len(out))
            out["PER"] = [fmt_ratio(v, "per", r) for v, r in zip(out["PER"], roe_series)]
        if "Forward PER" in out.columns:
            out["Forward PER"] = out["Forward PER"].apply(lambda x: fmt_ratio(x, "forward"))
        if "EV/EBITDA" in out.columns:
            out["EV/EBITDA"] = out["EV/EBITDA"].apply(lambda x: fmt_ratio(x, "ev_ebitda"))
        for col in ["PBR", "PSR", "ROE(%)", "영업이익률(%)", "매출성장률(%)"]:
            if col in out.columns:
                out[col] = out[col].apply(lambda x: f"{_safe(x):.2f}" if np.isfinite(_safe(x)) else "자료없음")
        for col in ["기업명", "섹터", "산업", "거래소"]:
            if col in out.columns:
                out[col] = out[col].replace([None, "", "nan", "None", np.nan], "자료없음")
        return out.drop(columns=["_mcap_raw"], errors="ignore")
    # Peer 데이터 품질 팩트체크
    def valid_ratio_count(df, cols):
        if df is None or df.empty:
            return 0, 0
        total = len(df) * len(cols)
        ok = 0
        for col in cols:
            if col in df.columns:
                vals = pd.to_numeric(df[col], errors="coerce")
                ok += int(((vals > 0) & np.isfinite(vals)).sum())
        return ok, total
    d_ok, d_total = valid_ratio_count(domestic_df, ["PER", "PBR", "PSR", "EV/EBITDA"])
    o_ok, o_total = valid_ratio_count(overseas_df, ["PER", "PBR", "PSR", "EV/EBITDA"])
    render_dashboard_cards([
        {"icon": "🇰🇷", "title": "국내 Peer 데이터 품질", "value": f"{d_ok}/{d_total}" if d_total else "N/A", "caption": "PER/PBR/PSR/EV·EBITDA 유효값", "status": "good" if d_total and d_ok/d_total >= 0.55 else "warn" if d_total else "info"},
        {"icon": "🌎", "title": "해외 Peer 데이터 품질", "value": f"{o_ok}/{o_total}" if o_total else "N/A", "caption": "PER/PBR/PSR/EV·EBITDA 유효값", "status": "good" if o_total and o_ok/o_total >= 0.55 else "warn" if o_total else "info"},
    ], cols_per_row=(1 if compact_mode else 2))

    st.markdown("**🇰🇷 국내 경쟁사 비교**")
    dshow = format_peer(domestic_df)
    if not dshow.empty:
        st.dataframe(dshow, width='stretch', hide_index=True)
        st.caption("국내 Peer의 PER/PBR이 N/A인 경우 Yahoo 원천 데이터 또는 해당 기업의 순손실/자본잠식/재무제표 누락 가능성이 있습니다. 가능한 경우 재무제표 기반으로 보정 계산했습니다.")
    else:
        st.info("국내 경쟁사 데이터를 충분히 가져오지 못했습니다.")

    st.markdown("**🌎 해외 경쟁사 비교**")
    oshow = format_peer(overseas_df)
    if not oshow.empty:
        st.dataframe(oshow, width='stretch', hide_index=True)
    else:
        st.info("해외 경쟁사 데이터를 충분히 가져오지 못했습니다.")

def render_company_analysis_tab(symbol, display_name, is_kr, unit, current_price,
                                P, FONT_MONO, fmt_price, abbreviate_num, esc,
                                render_section_title, render_dashboard_cards,
                                render_kpi_cards, render_report_card, render_info_lines,
                                compact_mode=False):
    render_section_title("기업 펀더멘털 분석", "밸류에이션·수익성·성장성·재무안정성·배당·애널리스트 컨센서스를 종합해 기업의 '체력'을 진단합니다.")
    with st.spinner("기업 재무 데이터 수집 중..."):
        data = fetch_company_fundamentals(symbol)
    if not data.get("available"):
        st.warning(f"📭 '{display_name}' 의 펀더멘털 데이터를 충분히 가져오지 못했습니다.\n\n"
                   "원인: ① 일부 해외/소형주·암호화폐는 재무 공시가 없음 ② yfinance 일시적 제한 ③ 네트워크 문제.\n"
                   "잠시 후 다시 시도하거나, 6자리 코드(국내) / 정확한 티커(해외)로 조회해 보세요.")
        return
    info = data.get("info", {}) or {}
    m = extract_metrics(data, current_price)
    scores = compute_fundamental_scores(m)
    cp = m["price"] if np.isfinite(m["price"]) else current_price
    grade_status = ("good" if scores["eng"] in ["A+", "A"] else
                    "warn" if scores["eng"] in ["B", "C"] else
                    "bad" if scores["eng"] in ["D", "E"] else "info")
    total_txt = f"{scores['total']:.0f}점" if np.isfinite(scores["total"]) else "N/A"
    render_dashboard_cards([
        {"icon": "🏅", "title": "펀더멘털 종합 등급",
         "value": f"{scores['grade']} ({scores['eng']})", "caption": f"종합점수 {total_txt} / 100",
         "help": "밸류에이션·수익성·성장성·안정성·배당 5개 영역을 가중합산한 펀더멘털 종합 등급입니다.",
         "message": scores["desc"], "status": grade_status},
        {"icon": "💰", "title": "시가총액",
         "value": fmt_money(m["market_cap"], is_kr),
         "caption": f"발행주식 {abbreviate_num(m['shares'])}주" if np.isfinite(m["shares"]) else "발행주식 N/A",
         "help": "기업의 시장 가치 총액입니다.", "message": f"베타 {fmt_num(m['beta'])}" if np.isfinite(m["beta"]) else "", "status": "info"},
        {"icon": "🏢", "title": "섹터 / 산업",
         "value": str(info.get("sector", "N/A")), "caption": str(info.get("industry", "")),
         "help": "기업이 속한 산업 분류입니다.", "status": "info"},
    ], cols_per_row=(1 if compact_mode else 3))
    render_section_title("핵심 투자지표")
    
    # ── [HTS 고도화] 핵심 투자 지표별 산출식, 수치대입, 전문가 실시간 평가 빌드 ──
    # PER 도움말
    per_val_txt = fmt_num(m["per"])
    per_help = f"📊 **PER (Price to Earnings Ratio - 주가수익비율): {per_val_txt}배**\n\n"
    per_help += "#### 📊 1. 공식 및 실제 수치 대입 연산\n"
    per_help += "기업의 주가가 1주당 벌어들이는 이익(EPS)의 몇 배로 거래되고 있는지를 나타냅니다.\n"
    per_help += "- 공식: `PER` = `현재 주가` ÷ `주당순이익(EPS)`\n"
    per_help += f"  - 대입: `{fmt_price(cp)}{unit}` ÷ `{fmt_num(m['eps'])}{unit}` = **{per_val_txt} 배**\n"
    per_help += f"  - 선행 PER (Forward PER) = **{fmt_num(m['forward_per'])} 배** (예상 EPS 기준)\n\n"
    per_help += "#### 👨‍🔬 2. 주식 전문가 입장의 평가\n"
    if np.isfinite(m["per"]):
        if m["per"] < 12:
            per_help += "🟢 **[평가: 절대 저평가]** PER 배수가 12배 미만으로 시장 및 동종업계 대비 **매우 매력적인 저평가 상태**입니다. 실적의 지속성만 입증된다면 하방 경직성이 보장되는 우수한 안전 마진을 가지고 있습니다."
        elif m["per"] > 30:
            per_help += "🔴 **[평가: 성장 프리미엄/고평가]** PER 배수가 30배 초과로 시장 평균 대비 **고평가 경계선**에 진입했습니다. 미래 매출 및 이익 성장성(성장률)이 가파르게 확인되지 않는다면 주가 급락 이격조정 리스크가 있습니다."
        else:
            per_help += "🟡 **[평가: 적정 수준 가치]** 주가 대비 이익률이 시장 평균 범위 내에서 **안정적이고 적정 수준의 멀티플**을 부여받고 있습니다. 이 경우 재무 안정성과 수급 흐름 위주의 판단이 타당합니다."
    else:
        per_help += "적용 가능한 PER 데이터가 부족합니다."

    # PBR 도움말
    pbr_val_txt = fmt_num(m["pbr"])
    pbr_help = f"🏦 **PBR (Price to Book Ratio - 주가순자산비율): {pbr_val_txt}배**\n\n"
    pbr_help += "#### 📊 1. 공식 및 실제 수치 대입 연산\n"
    pbr_help += "기업의 현재 주가가 기업 청산 가치인 1주당 순자산(BPS) 대비 몇 배 수준인지를 측정합니다.\n"
    pbr_help += "- 공식: `PBR` = `현재 주가` ÷ `주당순자산(BPS)`\n"
    per_bps_temp = m['book_value'] if np.isfinite(m['book_value']) else 1.0
    pbr_help += f"  - 대입: `{fmt_price(cp)}{unit}` ÷ `{fmt_price(per_bps_temp)}{unit}` = **{pbr_val_txt} 배**\n\n"
    pbr_help += "#### 👨‍🔬 2. 주식 전문가 입장의 평가\n"
    if np.isfinite(m["pbr"]):
        if m["pbr"] < 1.0:
            pbr_help += "🟢 **[평가: 자산가치 대비 극심한 저평가]** PBR 배수가 1.0배 미만으로, 현재 주가가 **청산가치에도 미치지 못하는 극도의 저평가 상태**입니다. 자산 가치의 훼손 가능성이 없다면 가치주 투자 관점에서 훌륭한 매수 기회입니다."
        elif m["pbr"] > 4.0:
            pbr_help += "🔴 **[평가: 무형자산 가치 집중형/고평가]** PBR 배수가 4.0배 이상으로 높은 수준입니다. 유형 자산보다 기술력, 브랜드, 플랫폼 등 **무형자산의 성장 프리미엄**이 주가에 크게 반영되어 있으므로, ROE 등 수익성 지표를 필히 연계해 보아야 합니다."
        else:
            pbr_help += "🟡 **[평가: 무난한 자산 배수]** 장부가치 비율이 무난한 정상 궤도 내에 있습니다. 급격한 지지선 붕괴 위험이 낮으며 평이한 지지력을 보입니다."
    else:
        pbr_help += "적용 가능한 PBR 데이터가 부족합니다."

    # ROE 도움말
    roe_val_txt = fmt_pct(m["roe"])
    roe_help = f"📈 **ROE (Return On Equity - 자기자본이익률): {roe_val_txt}**\n\n"
    roe_help += "#### 📊 1. 공식 및 실제 수치 대입 연산\n"
    roe_help += "주주들이 투자한 자기자본을 활용해 기업이 1년에 몇 %의 영업 성과 및 순이익을 창출했는지 측정하는 **최우선 수익성 지표**입니다.\n"
    roe_help += "- 공식: `ROE` = (순이익 ÷ 자기자본) × 100%\n"
    roe_help += f"  - 계산 결과: **{roe_val_txt}** (자기자본 대비 이 비율만큼의 복리 이익 창출)\n\n"
    roe_help += "#### 👨‍🔬 2. 주식 전문가 입장의 평가\n"
    if np.isfinite(m["roe"]):
        if m["roe"] >= 15.0:
            roe_help += "🟢 **[평가: 초우량 자본 효율성]** ROE가 15% 이상으로 **주주 자금 활용 능력이 매우 막강**한 초우량 수익성 기업입니다. 이런 높은 자본 효율성은 워렌 버핏이 가장 선호하는 기업 유형에 해당하며, 고마진 독과점 사업 모델을 지니고 있을 확률이 큽니다."
        elif m["roe"] < 6.0:
            roe_help += "🔴 **[평가: 자본 효율성 취약]** ROE가 6% 미만으로 **은행 예금 금리 수준에도 미치지 못하는 낮은 자본 운영 상태**입니다. 사업 모델의 근본적인 경쟁력 약화 상태일 수 있으며, 개선 징후가 없는 한 주가 멀티플의 저평가가 해소되기 어렵습니다."
        else:
            roe_help += "🟡 **[평가: 평균적 자본 운영]** 6%~15%의 평균적인 자본 효율성을 보입니다. 자본 효율성이 하향 추세가 아닌 횡보/우상향하고 있는지 시계열을 관찰하는 것이 좋습니다."
    else:
        roe_help += "적용 가능한 ROE 데이터가 부족합니다."

    # 배당수익률 도움말
    div_val_txt = fmt_pct(m["div_yield"])
    div_help = f"💵 **배당수익률 (Dividend Yield): {div_val_txt}**\n\n"
    div_help += "#### 📊 1. 공식 및 실제 수치 대입 연산\n"
    div_help += "현재 주가 대비 1년간 주주에게 환원하는 배당금의 현금 비율을 측정하는 주주환원 지표입니다.\n"
    div_help += "- 공식: `배당수익률` = `주당 연간 배당금` ÷ `현재가` × 100%\n"
    div_help += f"  - 계산 결과: **{div_val_txt}**\n\n"
    div_help += "#### 👨‍🔬 2. 주식 전문가 입장의 평가\n"
    if np.isfinite(m["div_yield"]):
        if m["div_yield"] >= 4.5:
            div_help += "🟢 **[평가: 매력적인 고배당 메리트]** 배당수익률이 4.5% 이상으로, **강력한 주주환원과 하방 주가 경직성**을 제공해 주는 고배당 매력주입니다. 금리 인하기나 약세장에서 훌륭한 피난처가 되며 복리 투자에 매우 유리합니다."
        elif m["div_yield"] == 0:
            div_help += "🟡 **[평가: 무배당/재투자형 성장주]** 배당 성향이 전혀 없습니다. 벌어들인 이익을 배당으로 주는 대신 **연구 개발(R&D)이나 시설 투자에 재투자하여 기업 가치를 높이려는 전형적인 고성장주**에 가깝습니다. 주가 상승을 통한 자본 이득에 집중하십시오."
        else:
            div_help += "🟡 **[평가: 일반 배당금 수준]** 평이한 시장 평균 수준의 배당 흐름입니다. 주주 환원 성향이 견조한지 점검용으로 좋습니다."
    else:
        div_help += "적용 가능한 배당 데이터가 부족합니다."

    # EPS 도움말
    eps_val_txt = f"{fmt_num(m['eps'])}{unit}"
    eps_help = f"🏅 **EPS (Earnings Per Share - 주당순이익): {eps_val_txt}**\n\n"
    eps_help += "#### 📊 1. 공식 및 실제 수치 대입 연산\n"
    eps_help += "기업이 발행한 주식 1주가 벌어들인 순이익 크기로, 가치 평가의 가장 원초적인 분모 가격입니다.\n"
    eps_help += "- 공식: `EPS` = `당기순이익` ÷ `총 발행주식수`\n"
    eps_help += f"  - 계산 결과: **{eps_val_txt}**\n\n"
    eps_help += "#### 👨‍🔬 2. 주식 전문가 입장의 평가\n"
    if np.isfinite(m["eps"]):
        if m["eps"] > 0:
            eps_help += "🟢 **[평가: 흑자 지속 구조]** 주당순이익이 플러스를 유지하여 **영업 흑자 펀더멘털**을 매끄럽게 유지하고 있습니다. 이 EPS가 전분기, 전년 동기 대비 우상향하고 있다면 강력한 이익 성장 사이클에 진입한 것입니다."
        else:
            eps_help += "🔴 **[평가: 적자 전환 리스크]** 주당순이익이 마이너스 상태로 **당기순손실(적자) 상태**입니다. 사업의 마진 훼손이나 일시적 대규모 비용 처리가 일어난 것인지 확인해야 하며, 밸류에이션 평가가 극도로 어렵습니다."
    else:
        eps_help += "적용 가능한 EPS 데이터가 부족합니다."

    render_kpi_cards([
        {"title": "현재가", "value": f"{fmt_price(cp)}{unit}", "help": f"야후파이낸스를 통해 {local_now_str} 기준 실시간 연산된 주가입니다.", "mode": "text"},
        {"title": "PER", "value": per_val_txt, "help": per_help, "mode": "text"},
        {"title": "PBR", "value": pbr_val_txt, "help": pbr_help, "mode": "text"},
        {"title": "ROE", "value": roe_val_txt, "help": roe_help, "mode": "text"},
        {"title": "배당수익률", "value": div_val_txt, "help": div_help, "mode": "text"},
        {"title": "EPS", "value": eps_val_txt, "help": eps_help, "mode": "text"},
    ], cols_per_row=(2 if compact_mode else 6))
    rng_fig = _price_range_chart(m, cp, P, FONT_MONO, unit)
    if rng_fig is not None:
        render_draggable_plotly_chart(rng_fig, use_container_width=True)
        render_chart_box_meaning_panel("fundamental_range", expanded=False, technical_lines=[f"현재가: {fmt_price(cp)}{unit}", f"52주 저점: {fmt_price(m.get('w52_low', np.nan))}{unit}", f"52주 고점: {fmt_price(m.get('w52_high', np.nan))}{unit}"], conclusion="현재 주가가 52주 범위에서 어느 정도 부담 구간인지 확인합니다.")
        st.divider()
    render_section_title("5대 영역 종합 진단")
    cL, cR = st.columns([1, 1])
    with cL:
        render_draggable_plotly_chart(_radar_chart(scores, P, FONT_MONO), use_container_width=True)
        render_chart_box_meaning_panel("fundamental_radar", expanded=False, technical_lines=[f"종합 펀더멘털 점수: {scores.get('total', 0):.0f}점", "5대 영역 중 약한 축을 먼저 점검해야 합니다."], conclusion="기업의 체력과 밸류에이션 균형을 확인합니다.")
        st.divider()
    with cR:
        for name, sc in scores["parts"].items():
            with st.container(border=True):
                t1, t2 = st.columns([3, 1])
                t1.markdown(f"**{name}**")
                t2.markdown(f"**{sc:.0f}점**" if (sc is not None and np.isfinite(sc)) else "**N/A**")
                st.progress(max(0.0, min(100.0, float(sc))) / 100.0 if (sc is not None and np.isfinite(sc)) else 0.0)
    # 밸류에이션
    render_section_title("① 밸류에이션 (Valuation)")
    per_msg, per_st = _interp_per(m["per"])
    pbr_msg, pbr_st = _interp_pbr(m["pbr"])
    render_dashboard_cards([
        {"icon": "📊", "title": "PER", "value": fmt_num(m["per"]), "caption": f"선행 PER {fmt_num(m['forward_per'])}",
         "help": "이익 대비 주가.", "message": per_msg, "status": per_st},
        {"icon": "🏦", "title": "PBR", "value": fmt_num(m["pbr"]), "caption": f"BPS {fmt_num(m['book_value'])}",
         "help": "순자산 대비 주가.", "message": pbr_msg, "status": pbr_st},
        {"icon": "💵", "title": "PSR", "value": fmt_num(m["psr"]), "caption": f"EV/Revenue {fmt_num(m['ev_rev'])}",
         "help": "매출 대비 주가.", "message": "매출 대비 저평가 신호." if (np.isfinite(m["psr"]) and m["psr"] < 1.5) else "매출 대비 보통~고평가." if np.isfinite(m["psr"]) else "데이터 없음",
         "status": "good" if (np.isfinite(m["psr"]) and m["psr"] < 1.5) else "warn" if np.isfinite(m["psr"]) else "info"},
        {"icon": "⚖️", "title": "EV/EBITDA · PEG", "value": fmt_num(m["ev_ebitda"]), "caption": f"PEG {fmt_num(m['peg'])}",
         "help": "EV/EBITDA는 기업가치 대비 영업현금창출력.", "status": "good" if (np.isfinite(m["peg"]) and 0 < m["peg"] < 1.0) else "info"},
    ], cols_per_row=(1 if compact_mode else 4))
    # 수익성
    render_section_title("② 수익성 (Profitability)")
    roe_msg, roe_st = _interp_roe(m["roe"])
    render_dashboard_cards([
        {"icon": "🔥", "title": "ROE", "value": fmt_pct(m["roe"]), "caption": f"ROA {fmt_pct(m['roa'])}",
         "help": "자기자본 대비 순이익.", "message": roe_msg, "status": roe_st},
        {"icon": "🏭", "title": "영업이익률", "value": fmt_pct(m["op_margin"]), "caption": f"매출총이익률 {fmt_pct(m['gross_margin'])}",
         "help": "본업으로 버는 마진.", "status": "good" if (np.isfinite(m["op_margin"]) and m["op_margin"] >= 15) else "warn" if np.isfinite(m["op_margin"]) else "info"},
        {"icon": "💎", "title": "순이익률", "value": fmt_pct(m["net_margin"]), "caption": f"EBITDA 마진 {fmt_pct(m['ebitda_margin'])}",
         "help": "최종적으로 손에 남는 이익률입니다.", "status": "good" if (np.isfinite(m["net_margin"]) and m["net_margin"] >= 10) else "warn" if np.isfinite(m["net_margin"]) else "info"},
    ], cols_per_row=(1 if compact_mode else 3))
    # 성장성
    render_section_title("③ 성장성 (Growth)")
    rg_msg, rg_st = _interp_growth(m["rev_growth"])
    eg_msg, eg_st = _interp_growth(m["earn_growth"])
    render_dashboard_cards([
        {"icon": "📈", "title": "매출 성장률 (YoY)", "value": fmt_pct(m["rev_growth"], signed=True),
         "caption": "전년 대비 매출 증감", "help": "외형 성장 속도입니다.", "message": rg_msg, "status": rg_st},
        {"icon": "🚀", "title": "이익 성장률 (YoY)", "value": fmt_pct(m["earn_growth"], signed=True),
         "caption": f"분기 이익성장 {fmt_pct(m['earn_q_growth'], signed=True)}", "help": "이익 증가 속도입니다.",
         "message": eg_msg, "status": eg_st},
        {"icon": "🧭", "title": "성장 vs 밸류 (PEG)", "value": fmt_num(m["peg"]),
         "caption": "성장 대비 PER", "help": "PEG = PER ÷ 이익성장률. 1 이하면 성장 대비 저평가.",
         "status": "good" if (np.isfinite(m["peg"]) and 0 < m["peg"] < 1) else "info"},
    ], cols_per_row=(1 if compact_mode else 3))
    # 재무 안정성
    render_section_title("④ 재무 안정성 (Financial Health)")
    de_msg, de_st = _interp_de(m["debt_to_equity"])
    cr = m["current_ratio"]
    render_dashboard_cards([
        {"icon": "🏗", "title": "부채비율 (D/E)", "value": fmt_pct(m["debt_to_equity"]) if np.isfinite(m["debt_to_equity"]) else "N/A",
         "caption": f"총부채 {fmt_money(m['total_debt'], is_kr)}", "help": "자기자본 대비 부채.",
         "message": de_msg, "status": de_st},
        {"icon": "💧", "title": "유동/당좌비율", "value": fmt_num(cr) if np.isfinite(cr) else "N/A",
         "caption": f"당좌비율 {fmt_num(m['quick_ratio'])}", "help": "단기 부채 상환 능력.",
         "status": "good" if (np.isfinite(cr) and cr >= 1.5) else "warn" if np.isfinite(cr) else "info"},
        {"icon": "🏦", "title": "현금 & 현금흐름", "value": fmt_money(m["total_cash"], is_kr),
         "caption": f"잉여현금흐름 {fmt_money(m['fcf'], is_kr)}", "help": "보유 현금과 잉여현금흐름(FCF).",
         "status": "good" if (np.isfinite(m["fcf"]) and m["fcf"] > 0) else "warn" if np.isfinite(m["fcf"]) else "info"},
    ], cols_per_row=(1 if compact_mode else 3))
    # 배당
    render_section_title("⑤ 배당 (Dividend)")
    has_div = np.isfinite(m["div_yield"]) and m["div_yield"] > 0
    if has_div:
        payout_ok = np.isfinite(m["payout"]) and 0 < m["payout"] <= 70
        render_dashboard_cards([
            {"icon": "💸", "title": "배당수익률", "value": fmt_pct(m["div_yield"]),
             "caption": f"주당 배당금 {fmt_num(m['div_rate'])}", "help": "연 배당 ÷ 주가.",
             "status": "good" if m["div_yield"] >= 3 else "info"},
            {"icon": "🔁", "title": "배당성향 (Payout)", "value": fmt_pct(m["payout"]),
             "caption": f"5년 평균 배당수익률 {fmt_num(m['div_5y_avg'])}%", "help": "순이익 중 배당으로 지급하는 비율.",
             "status": "good" if payout_ok else "warn" if np.isfinite(m["payout"]) else "info"},
        ], cols_per_row=(1 if compact_mode else 2))
    else:
        st.info("이 기업은 현재 배당이 없거나 배당 데이터가 확인되지 않습니다.")
    # 재무제표 추이
    render_section_title("연간 실적 추이")
    trend_fig = _financial_trend_chart(data, is_kr, P, FONT_MONO)
    if trend_fig is not None:
        render_draggable_plotly_chart(trend_fig, use_container_width=True)
        render_chart_box_meaning_panel("fundamental_trend", expanded=False, technical_lines=["최근 연간 매출·이익 추세를 확인합니다.", "실적이 우상향이면 기술적 반등 신뢰도가 높아집니다."], conclusion="주가 상승이 실적 개선과 동행하는지 확인합니다.")
        st.divider()
    else:
        st.info("연간 재무제표 데이터를 가져오지 못했습니다.")
    # 애널리스트
    render_section_title("애널리스트 컨센서스")
    reco_kr, reco_st = _RECO_KR.get(m["reco_key"], ("의견 없음", "info"))
    n_an = int(m["n_analysts"]) if np.isfinite(m["n_analysts"]) else 0
    if np.isfinite(m["target_mean"]) and m["target_mean"] > 0 and np.isfinite(cp) and cp > 0:
        upside = (m["target_mean"] / cp - 1) * 100
        up_msg = f"평균 목표가까지 상승여력 {upside:+.1f}%"
        up_st = "good" if upside >= 10 else "warn" if upside >= -5 else "bad"
    else:
        upside = np.nan; up_msg = "목표주가 데이터가 없습니다."; up_st = "info"
    render_dashboard_cards([
        {"icon": "🗣", "title": "투자의견 컨센서스", "value": reco_kr,
         "caption": f"분석가 {n_an}명 / 평점 {fmt_num(m['reco_mean'])}", "help": "1(적극매수)~5(적극매도) 척도.",
         "status": reco_st},
        {"icon": "🎯", "title": "평균 목표주가", "value": f"{fmt_price(m['target_mean'])}{unit}" if np.isfinite(m["target_mean"]) else "N/A",
         "caption": f"최고 {fmt_price(m['target_high'])} / 최저 {fmt_price(m['target_low'])}{unit}" if np.isfinite(m["target_high"]) else "범위 N/A",
         "help": "분석가들의 평균 목표주가입니다.", "message": up_msg, "status": up_st},
        {"icon": "👥", "title": "지분 구조", "value": f"기관 {fmt_pct(m['held_inst'])}",
         "caption": f"내부자 {fmt_pct(m['held_insiders'])}", "help": "기관·내부자 보유 비중입니다.", "status": "info"},
    ], cols_per_row=(1 if compact_mode else 3))

    render_company_value_and_peer_section(symbol, info, m, display_name, is_kr, unit, P, FONT_MONO, fmt_price, abbreviate_num, render_section_title, render_dashboard_cards, render_info_lines, compact_mode=compact_mode)
    st.divider()
    # 종합 코멘트
    render_section_title("기업분석 종합 코멘트")
    strengths, weaknesses = [], []
    if np.isfinite(m["roe"]) and m["roe"] >= 12: strengths.append(f"ROE {m['roe']:.1f}%로 자본효율성이 우수")
    if np.isfinite(m["op_margin"]) and m["op_margin"] >= 15: strengths.append(f"영업이익률 {m['op_margin']:.1f}%로 본업 경쟁력 양호")
    if np.isfinite(m["rev_growth"]) and m["rev_growth"] >= 10: strengths.append(f"매출 성장률 {m['rev_growth']:+.1f}%로 외형 성장 지속")
    if np.isfinite(m["debt_to_equity"]) and m["debt_to_equity"] < 80: strengths.append(f"부채비율 {m['debt_to_equity']:.0f}%로 재무 안정")
    if has_div and m["div_yield"] >= 3: strengths.append(f"배당수익률 {m['div_yield']:.1f}%로 주주환원 매력")
    if np.isfinite(m["per"]) and 0 < m["per"] < 12: strengths.append(f"PER {m['per']:.1f}배로 이익 대비 저평가 가능")
    if np.isfinite(m["per"]) and m["per"] > 40: weaknesses.append(f"PER {m['per']:.1f}배로 고평가 부담")
    if np.isfinite(m["debt_to_equity"]) and m["debt_to_equity"] >= 200: weaknesses.append(f"부채비율 {m['debt_to_equity']:.0f}%로 재무 리스크 유의")
    if np.isfinite(m["rev_growth"]) and m["rev_growth"] < 0: weaknesses.append(f"매출 성장률 {m['rev_growth']:+.1f}%로 역성장")
    if np.isfinite(m["net_margin"]) and m["net_margin"] < 0: weaknesses.append("순이익 적자 상태")
    if np.isfinite(m["current_ratio"]) and m["current_ratio"] < 1.0: weaknesses.append(f"유동비율 {m['current_ratio']:.2f}로 단기 유동성 주의")
    if np.isfinite(m["payout"]) and m["payout"] > 90: weaknesses.append(f"배당성향 {m['payout']:.0f}%로 배당 지속성 점검 필요")
    if not strengths: strengths.append("뚜렷한 강점 지표가 데이터상 확인되지 않습니다.")
    if not weaknesses: weaknesses.append("뚜렷한 약점 지표는 데이터상 확인되지 않습니다.")
    render_info_lines("✅ 펀더멘털 강점", strengths, icon="💪")
    render_info_lines("⚠️ 점검 포인트", weaknesses, icon="🔍")
    summary = (f"<strong>{esc(display_name)}</strong>의 펀더멘털 종합 등급은 "
               f"<strong>{scores['grade']} ({scores['eng']})</strong> · 종합점수 <strong>{total_txt}</strong>입니다. "
               f"{esc(scores['desc'])} 밸류에이션 {scores['parts']['밸류에이션']:.0f}점, 수익성 {scores['parts']['수익성']:.0f}점, "
               f"성장성 {scores['parts']['성장성']:.0f}점, 안정성 {scores['parts']['안정성']:.0f}점"
               + (f", 배당 {scores['parts']['배당']:.0f}점" if scores['parts']['배당'] is not None and np.isfinite(scores['parts']['배당']) else "")
               + f"으로 평가됩니다. "
               + (f"애널리스트 평균 목표주가는 {fmt_price(m['target_mean'])}{unit}로 현재가 대비 상승여력 {upside:+.1f}% 수준입니다. " if np.isfinite(upside) else "")
               + "펀더멘털은 기업의 '체력'이며, 실제 매매 타이밍은 기술적 분석 탭과 반드시 함께 판단하세요.").replace("nan점", "N/A")
    render_report_card("기업분석 한 줄 결론", summary, icon="🏢")
    biz = info.get("longBusinessSummary")
    if biz:
        with st.expander("📄 사업 개요 (회사 설명 · 원문)", expanded=False):
            st.write(str(biz))
            web = info.get("website")
            if web:
                st.markdown(f"🌐 [{web}]({web})")
    st.caption("데이터 출처: yfinance(Yahoo Finance). 본 분석은 투자 참고용입니다.")



# ═══════════════════════════════════════════════════════════════
# VALUATION UPGRADE — Fair Value / Overseas Peer PER / Market Calendar
# ═══════════════════════════════════════════════════════════════

PEER_MAP_BY_KEYWORD = {
    "semiconductor": ["NVDA", "AMD", "INTC", "AVGO", "QCOM", "TSM", "ASML", "MU", "TXN"],
    "chip": ["NVDA", "AMD", "INTC", "AVGO", "QCOM", "TSM", "ASML", "MU", "TXN"],
    "technology": ["AAPL", "MSFT", "GOOGL", "META", "NVDA", "ORCL", "ADBE", "CRM"],
    "software": ["MSFT", "ORCL", "ADBE", "CRM", "NOW", "INTU", "SAP"],
    "internet": ["GOOGL", "META", "AMZN", "NFLX", "BIDU", "SPOT"],
    "auto": ["TSLA", "TM", "GM", "F", "STLA", "RACE", "HMC"],
    "automobile": ["TSLA", "TM", "GM", "F", "STLA", "RACE", "HMC"],
    "bank": ["JPM", "BAC", "WFC", "C", "GS", "MS", "HSBC"],
    "financial": ["JPM", "BAC", "WFC", "C", "GS", "MS", "BLK"],
    "biotech": ["AMGN", "GILD", "REGN", "VRTX", "BIIB", "MRNA"],
    "pharma": ["LLY", "JNJ", "PFE", "MRK", "ABBV", "NVO", "AZN"],
    "healthcare": ["UNH", "JNJ", "LLY", "MRK", "ABBV", "TMO"],
    "telecom": ["VZ", "T", "TMUS", "CHTR", "CMCSA", "SKM", "KT"],
    "energy": ["XOM", "CVX", "SHEL", "BP", "COP", "EOG"],
    "chemical": ["DOW", "DD", "LIN", "APD", "BASFY", "LYB"],
    "steel": ["NUE", "STLD", "MT", "CLF", "PKX"],
    "defense": ["LMT", "RTX", "NOC", "GD", "BA"],
    "retail": ["WMT", "COST", "TGT", "HD", "LOW"],
    "consumer": ["PG", "KO", "PEP", "MDLZ", "CL", "KMB"],
}

PEER_MAP_BY_SYMBOL = {
    "005930.KS": ["AAPL", "SONY", "TSM", "MU", "INTC", "QCOM", "NVDA"],
    "000660.KS": ["MU", "WDC", "STX", "NVDA", "AMD", "TSM"],
    "035420.KS": ["GOOGL", "META", "BIDU", "SPOT"],
    "035720.KS": ["META", "TCEHY", "BIDU", "SPOT"],
    "005380.KS": ["TSLA", "TM", "GM", "F", "HMC", "STLA"],
    "000270.KS": ["TSLA", "TM", "GM", "F", "HMC", "STLA"],
    "207940.KS": ["LLY", "NVO", "AMGN", "GILD", "REGN", "VRTX"],
    "068270.KS": ["AMGN", "GILD", "REGN", "VRTX", "BIIB"],
    "005490.KS": ["NUE", "STLD", "MT", "CLF", "PKX"],
    "105560.KS": ["JPM", "BAC", "WFC", "C", "HSBC"],
    "055550.KS": ["JPM", "BAC", "WFC", "C", "HSBC"],
    "086790.KS": ["JPM", "BAC", "WFC", "C", "HSBC"],
    "017670.KS": ["VZ", "T", "TMUS", "SKM", "KT"],
    "030200.KS": ["VZ", "T", "TMUS", "SKM"],
}


def val_is_finite(v) -> bool:
    try:
        return np.isfinite(float(v))
    except Exception:
        return False


def val_is_positive(v) -> bool:
    try:
        return np.isfinite(float(v)) and float(v) > 0
    except Exception:
        return False


def median_positive(values, min_n: int = 2):
    xs = []
    for v in values:
        try:
            f = float(v)
            if np.isfinite(f) and f > 0:
                xs.append(f)
        except Exception:
            pass
    return float(np.median(xs)) if len(xs) >= min_n else np.nan


def infer_overseas_peers(symbol: str, info: dict, max_peers: int = 8) -> List[str]:
    sym = str(symbol).upper().strip()
    if sym in PEER_MAP_BY_SYMBOL:
        return PEER_MAP_BY_SYMBOL[sym][:max_peers]
    sector = str(info.get("sector", "") or "").lower()
    industry = str(info.get("industry", "") or "").lower()
    text = f"{sector} {industry}"
    peers = []
    for key, arr in PEER_MAP_BY_KEYWORD.items():
        if key in text:
            peers.extend(arr)
    if not peers:
        if "technology" in sector:
            peers = ["AAPL", "MSFT", "GOOGL", "META", "NVDA", "ORCL", "ADBE"]
        elif "financial" in sector:
            peers = ["JPM", "BAC", "WFC", "C", "GS", "MS"]
        elif "health" in sector:
            peers = ["UNH", "JNJ", "LLY", "MRK", "ABBV", "TMO"]
        elif "communication" in sector:
            peers = ["GOOGL", "META", "NFLX", "VZ", "T", "TMUS"]
        elif "consumer" in sector:
            peers = ["AMZN", "WMT", "COST", "PG", "KO", "PEP"]
        elif "energy" in sector:
            peers = ["XOM", "CVX", "SHEL", "BP", "COP"]
        else:
            peers = ["AAPL", "MSFT", "GOOGL", "NVDA", "JPM", "UNH"]
    out = []
    for p in peers:
        p = str(p).upper().strip()
        if p and p != sym and not p.endswith((".KS", ".KQ")) and p not in out:
            out.append(p)
    return out[:max_peers]


@st.cache_data(show_spinner=False, ttl=6 * 3600)
def fetch_peer_snapshot(peer_tickers: Tuple[str, ...]) -> pd.DataFrame:
    rows = []
    for tk in peer_tickers:
        try:
            info = yf.Ticker(tk).info or {}
            rows.append({
                "Ticker": tk,
                "기업명": info.get("shortName") or info.get("longName") or tk,
                "거래소": info.get("exchange", ""),
                "섹터": info.get("sector", ""),
                "산업": info.get("industry", ""),
                "시가총액": _safe(info.get("marketCap")),
                "PER": _safe(info.get("trailingPE")),
                "Forward PER": _safe(info.get("forwardPE")),
                "PBR": _safe(info.get("priceToBook")),
                "PSR": _safe(info.get("priceToSalesTrailing12Months")),
                "EV/EBITDA": _safe(info.get("enterpriseToEbitda")),
                "ROE(%)": _safe(info.get("returnOnEquity")) * 100 if val_is_finite(info.get("returnOnEquity")) else np.nan,
                "영업이익률(%)": _safe(info.get("operatingMargins")) * 100 if val_is_finite(info.get("operatingMargins")) else np.nan,
            })
        except Exception:
            continue
    return pd.DataFrame(rows)


def compute_fair_value_models(m: dict, peer_df: pd.DataFrame, is_kr: bool) -> dict:
    price = _safe(m.get("price"))
    eps = _safe(m.get("eps"))
    forward_eps = _safe(m.get("forward_eps"))
    bps = _safe(m.get("book_value"))
    shares = _safe(m.get("shares"))
    revenue = _safe(m.get("total_revenue"))
    ebitda = _safe(m.get("ebitda"))
    fcf = _safe(m.get("fcf"))
    cash = _safe(m.get("total_cash"))
    debt = _safe(m.get("total_debt"))
    target_mean = _safe(m.get("target_mean"))
    beta = _safe(m.get("beta"), 1.0)
    peer_df = peer_df if isinstance(peer_df, pd.DataFrame) else pd.DataFrame()

    per_median = median_positive(peer_df["PER"].tolist() if "PER" in peer_df else [])
    fper_median = median_positive(peer_df["Forward PER"].tolist() if "Forward PER" in peer_df else [])
    pbr_median = median_positive(peer_df["PBR"].tolist() if "PBR" in peer_df else [])
    psr_median = median_positive(peer_df["PSR"].tolist() if "PSR" in peer_df else [])
    ev_ebitda_median = median_positive(peer_df["EV/EBITDA"].tolist() if "EV/EBITDA" in peer_df else [])

    own_per = _safe(m.get("per"))
    own_forward_per = _safe(m.get("forward_per"))
    own_pbr = _safe(m.get("pbr"))
    own_psr = _safe(m.get("psr"))
    own_ev_ebitda = _safe(m.get("ev_ebitda"))
    models = []

    per_base = fper_median if val_is_positive(fper_median) and val_is_positive(forward_eps) else per_median
    eps_base = forward_eps if val_is_positive(fper_median) and val_is_positive(forward_eps) else eps
    if val_is_positive(per_base) and val_is_positive(eps_base):
        models.append({"모델": "Peer PER", "적정주가": eps_base * per_base, "가중치": 0.28,
                       "핵심가정": f"EPS {eps_base:,.2f} × 해외 Peer PER {per_base:.2f}배",
                       "근거": "동종업계 이익 배수 중앙값을 적용한 상대가치 평가", "적용배수": per_base,
                       "현재배수": own_forward_per if val_is_positive(own_forward_per) else own_per})
    if val_is_positive(pbr_median) and val_is_positive(bps):
        models.append({"모델": "Peer PBR", "적정주가": bps * pbr_median, "가중치": 0.14,
                       "핵심가정": f"BPS {bps:,.2f} × 해외 Peer PBR {pbr_median:.2f}배",
                       "근거": "순자산 대비 시장 평가 수준 비교", "적용배수": pbr_median, "현재배수": own_pbr})
    if val_is_positive(psr_median) and val_is_positive(revenue) and val_is_positive(shares):
        sps = revenue / shares
        models.append({"모델": "Peer PSR", "적정주가": sps * psr_median, "가중치": 0.10,
                       "핵심가정": f"SPS {sps:,.2f} × 해외 Peer PSR {psr_median:.2f}배",
                       "근거": "매출 기반 상대가치 평가", "적용배수": psr_median, "현재배수": own_psr})
    if val_is_positive(ev_ebitda_median) and val_is_positive(ebitda) and val_is_positive(shares):
        net_debt = (debt if val_is_finite(debt) else 0) - (cash if val_is_finite(cash) else 0)
        fair = (ebitda * ev_ebitda_median - net_debt) / shares
        if val_is_positive(fair):
            models.append({"모델": "Peer EV/EBITDA", "적정주가": fair, "가중치": 0.18,
                           "핵심가정": f"EBITDA × 해외 Peer EV/EBITDA {ev_ebitda_median:.2f}배 - 순차입금",
                           "근거": "자본구조 차이를 보정한 기업가치 평가", "적용배수": ev_ebitda_median, "현재배수": own_ev_ebitda})

    growth_candidates = [x for x in [_safe(m.get("rev_growth")), _safe(m.get("earn_growth"))] if val_is_finite(x)]
    growth = float(np.nanmedian(growth_candidates)) / 100.0 if growth_candidates else 0.03
    growth = float(np.clip(growth, -0.03, 0.12))
    terminal_g = 0.020 if is_kr else 0.025
    beta = beta if val_is_finite(beta) and beta > 0 else 1.0
    discount = (0.095 if is_kr else 0.085) + max(0, beta - 1.0) * 0.015
    discount = float(np.clip(discount, 0.075, 0.14))
    if val_is_positive(fcf) and val_is_positive(shares) and discount > terminal_g:
        pv = 0.0
        fcf_t = fcf
        for year in range(1, 6):
            fcf_t *= (1 + growth)
            pv += fcf_t / ((1 + discount) ** year)
        tv = fcf_t * (1 + terminal_g) / (discount - terminal_g)
        equity_value = pv + tv / ((1 + discount) ** 5) + ((cash if val_is_finite(cash) else 0) - (debt if val_is_finite(debt) else 0))
        fair = equity_value / shares
        if val_is_positive(fair):
            models.append({"모델": "DCF", "적정주가": fair, "가중치": 0.22,
                           "핵심가정": f"FCF 성장률 {growth*100:.1f}%, 할인율 {discount*100:.1f}%, 영구성장률 {terminal_g*100:.1f}%",
                           "근거": "잉여현금흐름을 현재가치로 환산한 내재가치 평가", "적용배수": np.nan, "현재배수": np.nan})
    if val_is_positive(target_mean):
        models.append({"모델": "Analyst Target", "적정주가": target_mean, "가중치": 0.08,
                       "핵심가정": f"애널리스트 평균 목표가 {target_mean:,.0f}",
                       "근거": "시장 컨센서스 참고치", "적용배수": np.nan, "현재배수": np.nan})

    if not models:
        return {"available": False, "reason": "EPS/BPS/매출/EBITDA/FCF/Peer 데이터 부족", "models": pd.DataFrame(), "peer_medians": {}}

    valid = []
    for r in models:
        fair = _safe(r["적정주가"])
        if not val_is_positive(fair):
            continue
        r = r.copy()
        if val_is_positive(price) and (fair < price * 0.15 or fair > price * 6.0):
            r["비고"] = "극단값 후보(가중치 축소)"
            r["가중치"] *= 0.35
        else:
            r["비고"] = "정상 반영"
        valid.append(r)
    weight_sum = sum(float(r["가중치"]) for r in valid)
    if weight_sum <= 0:
        return {"available": False, "reason": "유효 모델 가중치 부족", "models": pd.DataFrame(models), "peer_medians": {}}

    fair_value = sum(float(r["적정주가"]) * float(r["가중치"]) for r in valid) / weight_sum
    vals = [float(r["적정주가"]) for r in valid if val_is_positive(r["적정주가"])]
    fair_low = float(np.percentile(vals, 25)) if len(vals) >= 2 else fair_value * 0.90
    fair_high = float(np.percentile(vals, 75)) if len(vals) >= 2 else fair_value * 1.10
    upside = (fair_value / price - 1) * 100 if val_is_positive(price) else np.nan
    if not val_is_finite(upside):
        rating, status, comment = "평가불가", "info", "현재가 데이터 부족"
    elif upside >= 35:
        rating, status, comment = "강한 저평가", "good", "적정가 대비 상승여력이 매우 큽니다."
    elif upside >= 15:
        rating, status, comment = "저평가", "good", "적정가 대비 의미 있는 상승여력이 있습니다."
    elif upside >= -10:
        rating, status, comment = "적정가 근처", "warn", "현재가는 적정가 범위에 근접해 있습니다."
    elif upside >= -25:
        rating, status, comment = "고평가 주의", "warn", "계산된 적정가보다 다소 높습니다."
    else:
        rating, status, comment = "고평가", "bad", "계산된 적정가보다 상당히 높습니다."

    df_models = pd.DataFrame(valid)
    df_models["상승여력(%)"] = df_models["적정주가"].apply(lambda x: (x / price - 1) * 100 if val_is_positive(x) and val_is_positive(price) else np.nan)
    return {"available": True, "fair_value": fair_value, "fair_low": fair_low, "fair_high": fair_high, "upside": upside,
            "rating": rating, "status": status, "comment": comment, "models": df_models,
            "peer_medians": {"PER": per_median, "Forward PER": fper_median, "PBR": pbr_median, "PSR": psr_median, "EV/EBITDA": ev_ebitda_median},
            "assumptions": {"growth": growth, "discount": discount, "terminal_g": terminal_g, "price": price}}


def build_valuation_outlook(m: dict, valuation: dict) -> List[str]:
    lines = []
    upside = valuation.get("upside", np.nan)
    if val_is_finite(upside):
        lines.append(f"복합 적정주가 기준 상승여력은 {upside:+.1f}%입니다.")
    if val_is_finite(m.get("roe")):
        lines.append(f"ROE {m['roe']:.1f}%: " + ("자본효율성이 우수해 프리미엄을 일부 정당화합니다." if m["roe"] >= 15 else "자본효율성 개선 여부를 점검해야 합니다." if m["roe"] < 5 else "보통 이상의 자본효율성입니다."))
    if val_is_finite(m.get("rev_growth")):
        lines.append(f"매출 성장률 {m['rev_growth']:+.1f}%: " + ("외형 성장 모멘텀이 우호적입니다." if m["rev_growth"] >= 10 else "역성장으로 멀티플 할인 요인입니다." if m["rev_growth"] < 0 else "완만한 성장/정체 구간입니다."))
    if val_is_finite(m.get("earn_growth")):
        lines.append(f"이익 성장률 {m['earn_growth']:+.1f}%: " + ("EPS 개선 기대가 있습니다." if m["earn_growth"] >= 10 else "이익 모멘텀 둔화가 리스크입니다." if m["earn_growth"] < 0 else "큰 폭의 이익 개선은 아직 제한적입니다."))
    if val_is_finite(m.get("debt_to_equity")) and m["debt_to_equity"] >= 200:
        lines.append(f"부채비율 {m['debt_to_equity']:.0f}%로 할인율 상승 및 재무 리스크를 반영해야 합니다.")
    if val_is_finite(m.get("fcf")):
        lines.append("잉여현금흐름이 양수라 DCF 신뢰도가 상대적으로 높습니다." if m["fcf"] > 0 else "잉여현금흐름이 음수라 DCF 결과는 보수적으로 해석해야 합니다.")
    return lines or ["재무 데이터가 제한적이므로 Peer PER/PBR 등 상대가치 지표 중심으로 보수적으로 판단해야 합니다."]


def render_valuation_upgrade_tab(symbol: str, display_name: str, is_kr: bool, unit: str, current_price: float,
                                 P, FONT_MONO, fmt_price, abbreviate_num, esc,
                                 render_section_title, render_dashboard_cards,
                                 render_kpi_cards, render_report_card, render_info_lines,
                                 compact_mode=False):
    render_section_title("밸류에이션+ 적정주가 분석", "해외 동종업계 PER와 PER/PBR/PSR/EV·EBITDA/DCF를 결합해 적정주가와 산출근거를 계산합니다.")
    with st.spinner("밸류에이션 데이터 수집 및 적정주가 계산 중..."):
        data = fetch_company_fundamentals(symbol)
    if not data.get("available"):
        st.warning("펀더멘털 데이터가 부족해 밸류에이션 계산을 수행할 수 없습니다.")
        return
    info = data.get("info", {}) or {}
    m = extract_metrics(data, current_price)
    scores = compute_fundamental_scores(m)
    peers = infer_overseas_peers(symbol, info)
    peer_df = fetch_peer_snapshot(tuple(peers))
    valuation = compute_fair_value_models(m, peer_df, is_kr)
    if not valuation.get("available"):
        st.warning(valuation.get("reason", "적정주가 계산 불가"))
        if peer_df is not None and not peer_df.empty:
            st.dataframe(peer_df, use_container_width=True, hide_index=True)
        return

    fair, fair_low, fair_high, upside = valuation["fair_value"], valuation["fair_low"], valuation["fair_high"], valuation["upside"]
    
    # ── [HTS 고도화] 복합 적정주가 산출 근거 텍스트 빌드 ──
    v_models_list = valuation.get("models").to_dict("records") if valuation.get("models") is not None else []
    fair_help_txt = ""
    if val_is_positive(fair):
        fair_help_txt = f"🎯 복합 적정주가는 {fmt_price(fair)}{unit} 입니다.\n\n"
        fair_help_txt += "**📊 산출 공식 및 수치 대입 근거:**\n"
        fair_help_txt += "각 평가 모델의 계산값에 가중치를 곱해 가중평균합니다.\n"
        fair_help_txt += "공식: (∑ (적정주가 × 가중치)) / (∑ 가중치)\n\n"
        
        for idx, r in enumerate(v_models_list):
            m_name = r.get("모델", "")
            m_val = float(r.get("적정주가", 0))
            m_wt = float(r.get("가중치", 0))
            m_hyp = r.get("핵심가정", "")
            m_note = r.get("비고", "정상 반영")
            
            fair_help_txt += f"**{idx+1}. {m_name} 모델** (가중치: {m_wt*100:.1f}%)\n"
            fair_help_txt += f"  - 공식/가정: {m_hyp}\n"
            fair_help_txt += f"  - 산출된 주가: **{fmt_price(m_val)}{unit}** ({m_note})\n\n"
    else:
        fair_help_txt = "데이터가 부족하여 적정주가를 계산할 수 없습니다."

    render_dashboard_cards([
        {"icon": "💎", "title": "복합 적정주가", "value": f"{fmt_price(fair)}{unit}", "caption": f"적정 범위 {fmt_price(fair_low)} ~ {fmt_price(fair_high)}{unit}", "help": fair_help_txt, "message": valuation["comment"], "status": valuation["status"]},
        {"icon": "📈", "title": "현재가 대비 여력", "value": f"{upside:+.1f}%", "caption": f"현재가 {fmt_price(m['price'])}{unit}", "help": "복합 적정주가와 현재가의 차이입니다.", "message": valuation["rating"], "status": valuation["status"]},
        {"icon": "🏅", "title": "펀더멘털 등급", "value": f"{scores['grade']} ({scores['eng']})", "caption": f"종합점수 {scores['total']:.0f}점" if val_is_finite(scores["total"]) else "N/A", "help": "수익성·성장성·안정성·배당·밸류에이션 종합 점수입니다.", "message": scores["desc"], "status": "good" if scores["eng"] in ["A+", "A"] else "warn" if scores["eng"] in ["B", "C"] else "bad"},
        {"icon": "🌎", "title": "해외 Peer 수", "value": f"{len(peer_df)}개", "caption": ", ".join(peers[:5]), "help": "섹터/산업/티커 기반으로 자동 선정한 해외 동종업계 비교기업입니다.", "status": "info"},
    ], cols_per_row=(1 if compact_mode else 4))

    render_section_title("적정주가 산출 근거")
    model_df = valuation["models"].copy()
    show_model = model_df.copy()
    show_model["적정주가"] = show_model["적정주가"].apply(lambda x: f"{x:,.0f}{unit}" if val_is_finite(x) else "N/A")
    show_model["상승여력(%)"] = show_model["상승여력(%)"].apply(lambda x: f"{x:+.1f}%" if val_is_finite(x) else "N/A")
    show_model["가중치"] = show_model["가중치"].apply(lambda x: f"{x*100:.0f}%")
    show_model["적용배수"] = show_model["적용배수"].apply(lambda x: f"{x:.2f}배" if val_is_finite(x) else "-")
    show_model["현재배수"] = show_model["현재배수"].apply(lambda x: f"{x:.2f}배" if val_is_finite(x) else "-")
    with st.popover("❓ 적정주가 산출 모델 설명 및 공식 보기"):
        st.markdown("""
        #### 💎 적정주가 산출 모델 공식 및 해설
        1. **Peer PER (주가수익비율) 모델**:
           - **공식**: $\\text{EPS (주당순이익)} \\times \\text{동종업계 평균 Forward PER}$
           - 동종업계(Peer) 이익 배수를 통해 기업의 상대적인 주가 적정성을 평가합니다.
        2. **Peer PBR (주가순자산비율) 모델**:
           - **공식**: $\\text{BPS (주당순자산)} \\times \\text{동종업계 평균 PBR}$
           - 동종업계 장부가치 비율을 적용하여 안정성 기준 적정주가를 도출합니다.
        3. **Peer PSR (주가매출비율) 모델**:
           - **공식**: $\\text{SPS (주당매출액)} \\times \\text{동종업계 평균 PSR}$
           - 매출 규모 기반 상대가치를 추정하며, 초기 성장 기업 분석에 유리합니다.
        4. **Peer EV/EBITDA 모델**:
           - **공식**: $(\\text{EBITDA} \\times \\text{Peer EV/EBITDA 배수} - \\text{순차입금}) / \\text{총 발행주식수}$
           - 현금창출능력과 자본구조 차이를 보정한 상대가치 산출 모델입니다.
        5. **DCF (현금흐름할인) 모델**:
           - **공식**: $\\text{내재가치} = \\left( \\sum_{t=1}^5 \\frac{\\text{FCF}_t}{(1+d)^t} + \\frac{\\text{FCF}_5 \\times (1+g)}{(d-g) \\times (1+d)^5} \\right) / \\text{주식수}$
           - 향후 5개년 잉여현금흐름(FCF)의 현재가치 합산 및 영구성장을 가정한 내재가치 평가 모델입니다.
        """)
    st.dataframe(show_model[["모델", "적정주가", "상승여력(%)", "가중치", "적용배수", "현재배수", "핵심가정", "근거", "비고"]], use_container_width=True, hide_index=True)
    st.divider()

    render_section_title("해외 동종업계 Peer PER")
    if peer_df is not None and not peer_df.empty:
        peer_show = peer_df.copy()
        for col in ["PER", "Forward PER", "PBR", "PSR", "EV/EBITDA", "ROE(%)", "영업이익률(%)"]:
            if col in peer_show.columns:
                peer_show[col] = peer_show[col].apply(lambda x: f"{x:.2f}" if val_is_finite(x) else "N/A")
        if "시가총액" in peer_show.columns:
            peer_show["시가총액"] = peer_show["시가총액"].apply(lambda x: abbreviate_num(x) if val_is_finite(x) else "N/A")
        st.dataframe(peer_show, use_container_width=True, hide_index=True)
        med = valuation["peer_medians"]
        render_kpi_cards([
            {"title": "Peer PER 중앙값", "value": f"{med.get('PER', np.nan):.2f}배" if val_is_finite(med.get("PER")) else "N/A", "mode": "text"},
            {"title": "Peer Forward PER", "value": f"{med.get('Forward PER', np.nan):.2f}배" if val_is_finite(med.get("Forward PER")) else "N/A", "mode": "text"},
            {"title": "Peer PBR", "value": f"{med.get('PBR', np.nan):.2f}배" if val_is_finite(med.get("PBR")) else "N/A", "mode": "text"},
            {"title": "Peer EV/EBITDA", "value": f"{med.get('EV/EBITDA', np.nan):.2f}배" if val_is_finite(med.get("EV/EBITDA")) else "N/A", "mode": "text"},
        ], cols_per_row=(2 if compact_mode else 4))
    else:
        st.info("해외 Peer 데이터를 충분히 가져오지 못했습니다.")
    st.divider()

    render_section_title("DCF 핵심 가정")
    ass = valuation.get("assumptions", {})
    render_dashboard_cards([
        {"icon": "📈", "title": "FCF 성장률", "value": f"{ass.get('growth', np.nan)*100:.1f}%" if val_is_finite(ass.get("growth")) else "N/A", "caption": "매출/이익 성장률 기반 보수 추정", "status": "info"},
        {"icon": "🏦", "title": "할인율", "value": f"{ass.get('discount', np.nan)*100:.1f}%" if val_is_finite(ass.get("discount")) else "N/A", "caption": "국가/베타 리스크 반영", "status": "info"},
        {"icon": "♾️", "title": "영구성장률", "value": f"{ass.get('terminal_g', np.nan)*100:.1f}%" if val_is_finite(ass.get("terminal_g")) else "N/A", "caption": "Terminal Growth", "status": "info"},
    ], cols_per_row=(1 if compact_mode else 3))

    render_section_title("향후 전망 및 판단 포인트")
    render_info_lines("밸류에이션 관점 전망", build_valuation_outlook(m, valuation), icon="🧭")
    conclusion = (f"<strong>{esc(display_name)}</strong>의 복합 적정주가는 <strong>{fmt_price(fair)}{unit}</strong>이며, 현재가 대비 "
                  f"<strong>{upside:+.1f}%</strong>의 여력이 계산됩니다. 적정주가 범위는 "
                  f"<strong>{fmt_price(fair_low)}~{fmt_price(fair_high)}{unit}</strong>입니다. 현재 판단은 <strong>{valuation['rating']}</strong>입니다. "
                  "본 적정주가는 공개 재무데이터와 시장 비교배수 기반 추정치이므로 실적, 금리, 업황, 환율, 수급, 차트 신호와 함께 확인해야 합니다.")
    render_report_card("밸류에이션 한 줄 결론", conclusion, icon="💎")
    st.download_button("📥 적정주가 산출표 CSV 다운로드", data=model_df.to_csv(index=False).encode("utf-8-sig"), file_name=f"{display_name}_fair_value_models.csv", mime="text/csv", use_container_width=True)
    st.caption("데이터 출처: yfinance/Yahoo Finance. 본 적정주가 계산은 투자 참고용이며 수익을 보장하지 않습니다.")


@st.cache_data(show_spinner=False, ttl=6 * 3600)
def fetch_symbol_calendar_events(symbol: str) -> pd.DataFrame:
    rows = []
    try:
        t = yf.Ticker(symbol)
        try:
            cal = t.calendar
            if isinstance(cal, pd.DataFrame) and not cal.empty:
                for idx, row in cal.iterrows():
                    for col in cal.columns:
                        rows.append({"날짜": pd.to_datetime(row[col], errors="coerce"), "구분": "종목 이벤트", "이벤트": str(idx), "세부내용": str(col)})
            elif isinstance(cal, dict):
                for k, v in cal.items():
                    vv = v[0] if isinstance(v, (list, tuple)) and len(v) > 0 else v
                    rows.append({"날짜": pd.to_datetime(vv, errors="coerce"), "구분": "종목 이벤트", "이벤트": str(k), "세부내용": ""})
        except Exception:
            pass
        try:
            ed = t.get_earnings_dates(limit=12)
            if isinstance(ed, pd.DataFrame) and not ed.empty:
                tmp = ed.reset_index()
                date_col = tmp.columns[0]
                for _, r in tmp.iterrows():
                    dt = pd.to_datetime(r[date_col], errors="coerce")
                    detail = []
                    for label, key in [("EPS 예상", "EPS Estimate"), ("실제 EPS", "Reported EPS"), ("서프라이즈", "Surprise(%)")]:
                        val = r.get(key, np.nan)
                        if val_is_finite(val):
                            detail.append(f"{label} {float(val):.2f}" + ("%" if key == "Surprise(%)" else ""))
                    rows.append({"날짜": dt, "구분": "실적", "이벤트": "실적 발표", "세부내용": " / ".join(detail)})
        except Exception:
            pass
        try:
            actions = t.actions
            if isinstance(actions, pd.DataFrame) and not actions.empty:
                actions = actions.tail(40).reset_index()
                date_col = actions.columns[0]
                for _, r in actions.iterrows():
                    dt = pd.to_datetime(r[date_col], errors="coerce")
                    div = r.get("Dividends", 0)
                    spl = r.get("Stock Splits", 0)
                    if val_is_finite(div) and float(div) > 0:
                        rows.append({"날짜": dt, "구분": "배당", "이벤트": "배당락/배당", "세부내용": f"배당 {float(div):.4f}"})
                    if val_is_finite(spl) and float(spl) > 0:
                        rows.append({"날짜": dt, "구분": "분할", "이벤트": "주식분할", "세부내용": f"분할비율 {float(spl):.4f}"})
        except Exception:
            pass
    except Exception:
        pass
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["날짜", "구분", "이벤트", "세부내용"])
    df["날짜"] = pd.to_datetime(df["날짜"], errors="coerce")
    df = df.dropna(subset=["날짜"]).drop_duplicates().sort_values("날짜").reset_index(drop=True)
    df["날짜"] = df["날짜"].dt.strftime("%Y-%m-%d")
    return df


@st.cache_data(show_spinner=False, ttl=24 * 3600)
def fetch_market_holidays(is_kr: bool, days_before: int = 30, days_after: int = 240) -> pd.DataFrame:
    today = pd.Timestamp(datetime.today().date())
    start = today - pd.Timedelta(days=days_before)
    end = today + pd.Timedelta(days=days_after)
    rows = []
    try:
        import pandas_market_calendars as mcal
        cal = mcal.get_calendar("XKRX" if is_kr else "NYSE")
        for h in cal.holidays().holidays:
            dt = pd.Timestamp(h)
            if start <= dt <= end:
                rows.append({"날짜": dt.strftime("%Y-%m-%d"), "구분": "휴장", "이벤트": "시장 휴장일", "세부내용": "KRX" if is_kr else "NYSE/Nasdaq"})
    except Exception:
        year_list = sorted(set([start.year, today.year, end.year]))
        fallback = [("01-01", "신정"), ("03-01", "삼일절"), ("05-05", "어린이날"), ("06-06", "현충일"), ("08-15", "광복절"), ("10-03", "개천절"), ("10-09", "한글날"), ("12-25", "성탄절")] if is_kr else [("01-01", "New Year's Day"), ("07-04", "Independence Day"), ("12-25", "Christmas")]
        for y in year_list:
            for md, name in fallback:
                dt = pd.Timestamp(f"{y}-{md}")
                if start <= dt <= end:
                    rows.append({"날짜": dt.strftime("%Y-%m-%d"), "구분": "휴장", "이벤트": name, "세부내용": "기본 휴일 데이터"})
    return pd.DataFrame(rows).sort_values("날짜").reset_index(drop=True) if rows else pd.DataFrame(columns=["날짜", "구분", "이벤트", "세부내용"])



@st.cache_data(show_spinner=False, ttl=10 * 60)
def fetch_toss_calendar_month(year: int, month: int) -> pd.DataFrame:
    """토스증권 WTS 캘린더 월간 이벤트 수집.

    토스증권 웹 캘린더가 사용하는 공개 웹 엔드포인트를 호출해 경제지표/국내외 실적/휴장/회사이벤트를 가져옵니다.
    엔드포인트 구조가 바뀌거나 접근이 제한되면 빈 DataFrame을 반환하고, 기존 Yahoo/휴장일 데이터로 fallback합니다.
    """
    rows = []
    try:
        import requests
        ym = f"{int(year):04d}-{int(month):02d}"
        url = f"https://wts-cert-api.tossinvest.com/api/v4/calendar/monthly/{ym}"
        headers = {
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json",
            "Origin": "https://www.tossinvest.com",
            "Referer": "https://www.tossinvest.com/calendar",
        }
        r = requests.post(url, headers=headers, timeout=8)
        if r.status_code != 200:
            return pd.DataFrame(columns=["날짜", "구분", "이벤트", "세부내용", "지역", "출처"])
        payload = r.json() or {}
        events = (payload.get("result") or {}).get("events") or []
        group_map = {
            "ECONOMIC": "경제지표",
            "KRX_EARNINGS_ANNOUNCEMENT": "실적",
            "USD_EARNINGS_ANNOUNCEMENT": "실적",
            "COMPANY_EVENT": "종목 이벤트",
            "HOLIDAY": "휴장",
            "ETC": "종목 이벤트",
        }
        for ev in events:
            try:
                ev_id = ev.get("id") or {}
                group = str(ev_id.get("group", ""))
                view = ev.get("view") or {}
                stock = ev.get("stockEarnings") or {}
                title = str(view.get("title") or ev_id.get("uniqueName") or "일정")
                date = ev.get("date") or stock.get("announceDateTime")
                cat = group_map.get(group, "종목 이벤트")
                country_type = None
                detail_parts = []

                econ = view.get("economicIndicatorValue") or {}
                if econ:
                    country_type = econ.get("countryType")
                    tm = econ.get("time")
                    actual = econ.get("actual")
                    forecast = econ.get("forecast")
                    hist = econ.get("historical")
                    unit = econ.get("unitPrefix") or econ.get("unit") or ""
                    if tm:
                        detail_parts.append(f"시간 {str(tm)[:5]}")
                    if val_is_finite(actual):
                        detail_parts.append(f"실제 {float(actual):g}{unit}")
                    if val_is_finite(forecast):
                        detail_parts.append(f"예상 {float(forecast):g}{unit}")
                    if val_is_finite(hist):
                        detail_parts.append(f"이전 {float(hist):g}{unit}")

                if stock:
                    country_type = stock.get("countryType") or country_type
                    market_status = stock.get("announceMarketStatusText")
                    code = stock.get("companyCode")
                    report_item = stock.get("reportItem")
                    eps = stock.get("eps")
                    eps_est = stock.get("epsEst")
                    sales = stock.get("sales")
                    sales_est = stock.get("salesEst")
                    op = stock.get("operatingProfit")
                    op_est = stock.get("operatingProfitEst")
                    if code:
                        detail_parts.append(f"코드 {code}")
                    if market_status:
                        detail_parts.append(str(market_status))
                    if report_item:
                        detail_parts.append(str(report_item))
                    if val_is_finite(eps):
                        detail_parts.append(f"EPS {float(eps):g}")
                    if val_is_finite(eps_est):
                        detail_parts.append(f"EPS예상 {float(eps_est):g}")
                    if val_is_finite(sales):
                        detail_parts.append(f"매출 {abbreviate_num(sales)}")
                    if val_is_finite(sales_est):
                        detail_parts.append(f"매출예상 {abbreviate_num(sales_est)}")
                    if val_is_finite(op):
                        detail_parts.append(f"영업익 {abbreviate_num(op)}")
                    if val_is_finite(op_est):
                        detail_parts.append(f"영업익예상 {abbreviate_num(op_est)}")

                subtitle = view.get("subtitle")
                if isinstance(subtitle, dict) and subtitle.get("text"):
                    detail_parts.append(str(subtitle.get("text")))

                if group == "KRX_EARNINGS_ANNOUNCEMENT":
                    region = "국내"
                elif group == "USD_EARNINGS_ANNOUNCEMENT":
                    region = "해외"
                elif str(country_type).lower() in ["kr", "korea", "domestic", "국내"]:
                    region = "국내"
                elif str(country_type).lower() in ["us", "usa", "overseas", "해외"]:
                    region = "해외"
                else:
                    region = "국내" if "한국" in title or "국내" in title else "해외" if "미국" in title or "해외" in title else "전체"

                rows.append({
                    "날짜": pd.to_datetime(date, errors="coerce"),
                    "구분": cat,
                    "이벤트": title,
                    "세부내용": " / ".join([x for x in detail_parts if x]),
                    "지역": region,
                    "출처": "토스증권",
                })
            except Exception:
                continue
    except Exception:
        return pd.DataFrame(columns=["날짜", "구분", "이벤트", "세부내용", "지역", "출처"])

    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["날짜", "구분", "이벤트", "세부내용", "지역", "출처"])
    df["날짜"] = pd.to_datetime(df["날짜"], errors="coerce")
    df = df.dropna(subset=["날짜"]).drop_duplicates().sort_values("날짜").reset_index(drop=True)
    df["날짜"] = df["날짜"].dt.strftime("%Y-%m-%d")
    return df


@st.cache_data(show_spinner=False, ttl=10 * 60)
def fetch_toss_calendar_months(month_keys: Tuple[str, ...]) -> pd.DataFrame:
    frames = []
    for key in month_keys:
        try:
            y, m = str(key).split("-")[:2]
            df = fetch_toss_calendar_month(int(y), int(m))
            if df is not None and not df.empty:
                frames.append(df)
        except Exception:
            continue
    if not frames:
        return pd.DataFrame(columns=["날짜", "구분", "이벤트", "세부내용", "지역", "출처"])
    out = pd.concat(frames, ignore_index=True).drop_duplicates().sort_values("날짜").reset_index(drop=True)
    return out


def build_market_calendar_html(events_df: pd.DataFrame, year: int, month: int) -> str:
    """토스증권 캘린더 스타일의 월간 다크 캘린더 HTML."""
    try:
        first = pd.Timestamp(year=year, month=month, day=1)
        last = first + pd.offsets.MonthEnd(0)
    except Exception:
        first = pd.Timestamp(datetime.today().date()).replace(day=1)
        last = first + pd.offsets.MonthEnd(0)

    events = events_df.copy() if isinstance(events_df, pd.DataFrame) else pd.DataFrame()
    if not events.empty:
        events["_dt"] = pd.to_datetime(events.get("날짜"), errors="coerce")
        events = events.dropna(subset=["_dt"])
    else:
        events = pd.DataFrame(columns=["날짜", "구분", "이벤트", "세부내용", "_dt"])

    by_day = {}
    for _, r in events.iterrows():
        dt = pd.Timestamp(r["_dt"]).normalize()
        if dt.year == year and dt.month == month:
            by_day.setdefault(dt.day, []).append(r)

    color_map = {
        "실적": ("#22d3ee", "rgba(34,211,238,0.16)"),
        "경제지표": ("#a78bfa", "rgba(167,139,250,0.16)"),
        "배당": ("#00d4a8", "rgba(0,212,168,0.16)"),
        "분할": ("#ffd166", "rgba(255,209,102,0.16)"),
        "휴장": ("#ff4d6d", "rgba(255,77,109,0.16)"),
        "종목 이벤트": ("#63b3ed", "rgba(99,179,237,0.16)"),
    }

    # Monday-first calendar grid
    start_pad = first.weekday()  # Mon=0
    days_in_month = int(last.day)
    cells = []
    for _ in range(start_pad):
        cells.append(None)
    cells.extend(range(1, days_in_month + 1))
    while len(cells) % 7 != 0:
        cells.append(None)

    today = pd.Timestamp(datetime.today().date())
    week_names = ["월", "화", "수", "목", "금", "토", "일"]
    html_parts = [f"""
    <style>
    .market-cal-wrap {{
        background: linear-gradient(145deg, #07101f 0%, #0b1528 100%);
        border: 1px solid rgba(99,179,237,0.18);
        border-radius: 16px;
        padding: 14px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.32);
    }}
    .market-cal-head {{
        display:flex; align-items:center; justify-content:space-between;
        margin-bottom: 12px; color:#e2ecf8; font-weight:900;
    }}
    .market-cal-title {{font-size: 1.15rem; color:#63b3ed;}}
    .market-cal-sub {{font-size:0.78rem; color:#9db4cf;}}
    .market-cal-grid {{display:grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap:8px;}}
    .market-cal-week {{
        text-align:center; color:#9db4cf; font-weight:800; font-size:0.82rem;
        padding: 7px 0; border-bottom:1px solid rgba(99,179,237,0.12);
    }}
    .market-cal-day {{
        min-height: 112px; height: auto; background: rgba(13,22,40,0.82);
        border:1px solid rgba(99,179,237,0.12); border-radius:12px;
        padding:8px; overflow: visible;
    }}
    .market-cal-day.empty {{background: rgba(13,22,40,0.25); border-color:rgba(99,179,237,0.05);}}
    .market-cal-date {{
        color:#e2ecf8; font-size:0.86rem; font-weight:900; margin-bottom:6px;
        display:flex; justify-content:space-between; align-items:center;
    }}
    .market-cal-date.today span {{
        background:#63b3ed; color:#06121f; border-radius:999px; padding:2px 7px;
    }}
    .market-cal-chip {{
        display:block; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
        font-size:0.70rem; font-weight:800; border-radius:7px;
        padding:3px 5px; margin-top:4px; border:1px solid rgba(255,255,255,0.08);
    }}
    .market-cal-details {{
        outline: none;
        margin-top: 4px;
    }}
    .market-cal-details summary::-webkit-details-marker {{
        display: none;
    }}
    .market-cal-details summary {{
        display: block;
        font-size:0.68rem; color:#63b3ed; font-weight: 800; cursor: pointer;
        text-align: center; background: rgba(99,179,237,0.08); border-radius: 6px; padding: 2px 4px;
        border: 1px dashed rgba(99,179,237,0.3);
        outline: none;
        list-style: none;
        user-select: none;
    }}
    .market-cal-details summary:hover {{
        background: rgba(99,179,237,0.18);
        color: #ffffff;
    }}
    .market-cal-details[open] summary {{
        color: #ff4d6d;
        background: rgba(255,77,109,0.1);
        border-color: rgba(255,77,109,0.3);
        margin-bottom: 4px;
    }}
    .market-cal-details summary .less-text {{
        display: none;
    }}
    .market-cal-details summary .more-text {{
        display: inline;
    }}
    .market-cal-details[open] summary .less-text {{
        display: inline;
    }}
    .market-cal-details[open] summary .more-text {{
        display: none;
    }}
    .market-cal-details-content {{
        display: flex;
        flex-direction: column;
        gap: 4px;
    }}
    @media (max-width: 760px) {{
        .market-cal-grid {{gap:5px;}}
        .market-cal-day {{min-height:86px; height: auto; padding:6px; overflow: visible;}}
        .market-cal-chip {{font-size:0.62rem; padding:2px 4px;}}
    }}
    </style>
    <div class="market-cal-wrap">
      <div class="market-cal-head">
        <div class="market-cal-title">📅 {year}년 {month}월 증시 캘린더</div>
        <div class="market-cal-sub">월간 일정 · 토스 스타일 뷰</div>
      </div>
      <div class="market-cal-grid">
    """]
    for w in week_names:
        html_parts.append(f'<div class="market-cal-week">{w}</div>')

    for day in cells:
        if day is None:
            html_parts.append('<div class="market-cal-day empty"></div>')
            continue
        is_today = (today.year == year and today.month == month and today.day == day)
        date_cls = "market-cal-date today" if is_today else "market-cal-date"
        html_parts.append(f'<div class="market-cal-day"><div class="{date_cls}"><span>{day}</span></div>')
        day_events = by_day.get(day, [])
        if len(day_events) <= 4:
            for r in day_events:
                cat = str(r.get("구분", "종목 이벤트"))
                fg, bg = color_map.get(cat, ("#63b3ed", "rgba(99,179,237,0.16)"))
                event = esc(str(r.get("이벤트", "")))
                detail = esc(str(r.get("세부내용", "")))
                label = f"{cat} · {event}" if event else cat
                title = f"{label} {detail}".strip()
                html_parts.append(f'<div class="market-cal-chip" title="{title}" style="color:{fg};background:{bg};">{esc(label)}</div>')
        else:
            for r in day_events[:3]:
                cat = str(r.get("구분", "종목 이벤트"))
                fg, bg = color_map.get(cat, ("#63b3ed", "rgba(99,179,237,0.16)"))
                event = esc(str(r.get("이벤트", "")))
                detail = esc(str(r.get("세부내용", "")))
                label = f"{cat} · {event}" if event else cat
                title = f"{label} {detail}".strip()
                html_parts.append(f'<div class="market-cal-chip" title="{title}" style="color:{fg};background:{bg};">{esc(label)}</div>')
            
            html_parts.append('<details class="market-cal-details">')
            html_parts.append(f'<summary><span class="more-text">+{len(day_events)-3}개 더보기</span><span class="less-text">접기</span></summary>')
            html_parts.append('<div class="market-cal-details-content">')
            for r in day_events[3:]:
                cat = str(r.get("구분", "종목 이벤트"))
                fg, bg = color_map.get(cat, ("#63b3ed", "rgba(99,179,237,0.16)"))
                event = esc(str(r.get("이벤트", "")))
                detail = esc(str(r.get("세부내용", "")))
                label = f"{cat} · {event}" if event else cat
                title = f"{label} {detail}".strip()
                html_parts.append(f'<div class="market-cal-chip" title="{title}" style="color:{fg};background:{bg};">{esc(label)}</div>')
            html_parts.append('</div></details>')
        html_parts.append('</div>')
    html_parts.append('</div></div>')
    return "".join(html_parts)


def render_market_calendar_tab(symbol: str, display_name: str, is_kr: bool, render_section_title, render_dashboard_cards, compact_mode=False):
    render_section_title(
        "증시캘린더",
        "토스증권 캘린더처럼 월별·주별 일정과 실적·배당·휴장 이벤트를 한 화면에서 확인합니다."
    )

    st.markdown(
        "🔗 참고 링크: [토스증권 증시 캘린더 바로가기](https://www.tossinvest.com/calendar)  "
        "\n\n앱 내부 캘린더는 **토스증권 월간 캘린더 데이터 + Yahoo Finance 종목 이벤트 + 시장 휴장일**을 합쳐 구성합니다."
    )

    with st.spinner("증시캘린더 데이터 수집 중..."):
        symbol_events = fetch_symbol_calendar_events(symbol)
        holidays = fetch_market_holidays(is_kr)

    # 지역/카테고리 보강
    if symbol_events is not None and not symbol_events.empty:
        symbol_events = symbol_events.copy()
        symbol_events["지역"] = "국내" if is_kr else "해외"
        symbol_events["출처"] = "Yahoo Finance"
    if holidays is not None and not holidays.empty:
        holidays = holidays.copy()
        holidays["지역"] = "국내" if is_kr else "해외"
        holidays["출처"] = "시장휴장일"

    today = pd.Timestamp(datetime.today().date())
    combined = pd.concat([symbol_events, holidays], ignore_index=True)
    if not combined.empty:
        combined["_dt"] = pd.to_datetime(combined["날짜"], errors="coerce")
        combined = combined.dropna(subset=["_dt"]).sort_values("_dt").reset_index(drop=True)
        if "지역" not in combined.columns:
            combined["지역"] = "국내" if is_kr else "해외"
    else:
        combined = pd.DataFrame(columns=["날짜", "구분", "이벤트", "세부내용", "지역", "출처", "_dt"])

    # 토스 캘린더 느낌의 필터 UI
    c1, c2, c3, c4 = st.columns([1.2, 1.1, 1.1, 1.2])
    month_base = today.replace(day=1)
    month_options = [(month_base + pd.DateOffset(months=i)) for i in range(-3, 10)]
    month_labels = [f"{d.year}년 {d.month}월" for d in month_options]
    default_idx = 3
    month_choice = c1.selectbox("월 선택", month_labels, index=default_idx, key="market_cal_month")
    selected_month = month_options[month_labels.index(month_choice)]
    region_filter = c2.selectbox("국내/해외", ["전체", "국내", "해외"], index=0, key="market_cal_region")
    cat_values = ["전체", "경제지표", "실적", "배당", "분할", "휴장", "종목 이벤트"]
    cat_filter = c3.selectbox("분류", cat_values, index=0, key="market_cal_category")
    view_mode = c4.radio("보기", ["월별", "주별"], horizontal=True, key="market_cal_view")

    # 선택 월 전후 데이터를 함께 가져와 이번 주/다가오는 일정까지 풍부하게 표시합니다.
    toss_months = []
    for offset in [-1, 0, 1, 2]:
        d = selected_month + pd.DateOffset(months=offset)
        toss_months.append(f"{int(d.year):04d}-{int(d.month):02d}")
    with st.spinner("토스증권 월간 캘린더 데이터 수집 중..."):
        toss_events = fetch_toss_calendar_months(tuple(toss_months))
    if toss_events is not None and not toss_events.empty:
        toss_events = toss_events.copy()
        toss_events["_dt"] = pd.to_datetime(toss_events["날짜"], errors="coerce")
        combined = pd.concat([combined, toss_events], ignore_index=True)
        combined["_dt"] = pd.to_datetime(combined["날짜"], errors="coerce")
        combined = combined.dropna(subset=["_dt"]).drop_duplicates(subset=["날짜", "구분", "이벤트", "세부내용", "지역", "출처"], keep="first").sort_values("_dt").reset_index(drop=True)

    filtered = combined.copy()
    if region_filter != "전체" and "지역" in filtered.columns:
        filtered = filtered[filtered["지역"].astype(str) == region_filter]
    if cat_filter != "전체" and "구분" in filtered.columns:
        filtered = filtered[filtered["구분"].astype(str) == cat_filter]

    upcoming = filtered[filtered["_dt"] >= today].copy() if not filtered.empty else pd.DataFrame()
    past = filtered[filtered["_dt"] < today].copy() if not filtered.empty else pd.DataFrame()

    next_event_txt, next_event_caption = "없음", ""
    if not upcoming.empty:
        r = upcoming.iloc[0]
        next_event_txt = f"{r['날짜']} · {r['이벤트']}"
        next_event_caption = f"{r['구분']} / {r.get('세부내용', '')}"

    month_events = filtered[(filtered["_dt"].dt.year == selected_month.year) & (filtered["_dt"].dt.month == selected_month.month)].copy() if not filtered.empty else pd.DataFrame()
    render_dashboard_cards([
        {"icon": "📅", "title": "선택 월 이벤트", "value": str(len(month_events)), "caption": f"{selected_month.year}년 {selected_month.month}월", "status": "info"},
        {"icon": "⏭️", "title": "가장 가까운 일정", "value": next_event_txt, "caption": next_event_caption, "status": "warn" if not upcoming.empty else "info"},
        {"icon": "🏛️", "title": "시장 구분", "value": "KRX" if is_kr else "US Market", "caption": f"필터: {region_filter} / {cat_filter}", "status": "info"},
    ], cols_per_row=(1 if compact_mode else 3))

    if view_mode == "월별":
        st.markdown(build_market_calendar_html(filtered, int(selected_month.year), int(selected_month.month)), unsafe_allow_html=True)
        
        # ── [HTS 고도화] 대화형 일정 돋보기 & 실시간 요약 카드 연동 ──
        if not month_events.empty:
            st.markdown("<h4 style='margin-top:1.2rem; color:#38bdf8;'>🔎 대화형 증시 일정 돋보기 & AI 요약 분석</h4>", unsafe_allow_html=True)
            st.caption("달력의 '+X개 더보기' 및 개별 일정을 아래의 인터랙티브 필터를 통해 날짜별로 확장 조회하고 상세 브리핑을 요약합니다.")
            
            dates_with_events = sorted(list(month_events["날짜"].astype(str).unique()))
            
            c_sel1, c_sel2 = st.columns([1.2, 2.8])
            selected_date = c_sel1.selectbox("📅 수집 날짜 선택", ["전체"] + dates_with_events, key=f"selectbox_cal_date_{symbol}")
            
            if selected_date != "전체":
                day_events = month_events[month_events["날짜"].astype(str) == selected_date]
                selected_event_name = c_sel2.selectbox("🔍 해당 일자 주요 이벤트 선택", list(day_events["이벤트"].unique()), key=f"selectbox_cal_event_{symbol}")
                target_events = day_events[day_events["이벤트"] == selected_event_name]
            else:
                selected_event_name = c_sel2.selectbox("🔍 선택 월 전체 이벤트 일람", list(month_events["이벤트"].unique()), key=f"selectbox_cal_event_all_{symbol}")
                target_events = month_events[month_events["이벤트"] == selected_event_name]
                
            if not target_events.empty:
                r_ev = target_events.iloc[0]
                ev_date = r_ev.get("날짜", "")
                ev_type = r_ev.get("구분", "일반")
                ev_title = r_ev.get("이벤트", "")
                ev_desc = r_ev.get("세부내용", "세부 정보 없음")
                ev_source = r_ev.get("출처", "통합")
                
                st.markdown(f"""
                <div style="background-color: #121b2d; border: 2px solid #38bdf8; border-radius: 12px; padding: 18px; margin-top: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.35);">
                    <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #1f2d47; padding-bottom: 10px; margin-bottom: 12px;">
                        <span style="font-size: 11px; font-weight: 800; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.05em;">📅 {ev_type} 일정 상세 브리핑</span>
                        <span style="background-color: #1e3a8a; color: #38bdf8; font-weight: bold; padding: 2px 8px; border-radius: 12px; font-size: 11px;">출처: {ev_source}</span>
                    </div>
                    <h3 style="color: #38bdf8; margin: 6px 0; font-size: 1.15rem;">{ev_title}</h3>
                    <p style="color: #cbd5e1; font-size: 13px; margin-bottom: 10px; font-weight: 600;">일정 일시: {ev_date}</p>
                    <div style="border-top: 1px dashed #1f2d47; padding-top: 10px; color: #e2e8f0; font-size: 13px; line-height: 1.6;">
                        <strong>🔍 세부 내용 및 투자 영향:</strong><br>
                        {ev_desc}
                    </div>
                </div>
                """, unsafe_allow_html=True)
    else:
        week_start = today - pd.Timedelta(days=today.weekday())
        week_end = week_start + pd.Timedelta(days=6)
        weekly = filtered[(filtered["_dt"] >= week_start) & (filtered["_dt"] <= week_end)].copy() if not filtered.empty else pd.DataFrame()
        render_section_title(f"이번 주 일정 ({week_start.strftime('%Y-%m-%d')} ~ {week_end.strftime('%Y-%m-%d')})")
        if not weekly.empty:
            st.dataframe(weekly.drop(columns=["_dt"], errors="ignore"), use_container_width=True, hide_index=True)
        else:
            st.info("이번 주 일정이 확인되지 않습니다.")

    st.divider()
    render_section_title("선택 월 상세 일정")
    if not month_events.empty:
        st.dataframe(month_events.drop(columns=["_dt"], errors="ignore"), use_container_width=True, hide_index=True)
    else:
        st.info("선택한 월의 일정이 확인되지 않습니다.")

    st.divider()
    render_section_title("다가오는 일정")
    if not upcoming.empty:
        st.dataframe(upcoming.head(40).drop(columns=["_dt"], errors="ignore"), use_container_width=True, hide_index=True)
    else:
        st.info("다가오는 종목/시장 이벤트가 확인되지 않습니다.")

    with st.expander("지난 이벤트 보기", expanded=False):
        if not past.empty:
            st.dataframe(past.tail(40).drop(columns=["_dt"], errors="ignore"), use_container_width=True, hide_index=True)
        else:
            st.info("지난 이벤트 데이터가 확인되지 않습니다.")

    if not filtered.empty:
        out = filtered.drop(columns=["_dt"], errors="ignore")
        st.download_button("📥 증시캘린더 CSV 다운로드", data=out.to_csv(index=False).encode("utf-8-sig"), file_name=f"{display_name}_market_calendar.csv", mime="text/csv", use_container_width=True)

    st.caption("실적 발표 예정일과 배당 데이터는 Yahoo Finance 제공 범위에 따라 누락될 수 있습니다. 토스증권 캘린더는 외부 참고 링크로 제공됩니다.")

saved_settings = load_user_settings()
if not st.session_state.get('watchlist'):
    st.session_state.watchlist = load_watchlist()

# ══════════════════════════════════════════════════════════════════════
# UI HEADER
# ══════════════════════════════════════════════════════════════════════

render_html(f"""
<div class='hero'>
    <div class='hero-title'>◈ QUANT TERMINAL PRO {APP_VERSION} · Fibonacci Master Patch</div>
    <div class='hero-sub'>기존 v22.0 컨셉에 <strong>피보나치 전용 심층 분석 엔진</strong>, <strong>공격적인 스크린샷 스타일 차트</strong>, <strong>실전형 매수/매도 시그널 문구</strong>, <strong>국내 주식 최적화 자동 파동 탐지</strong>를 병합한 통합 버전입니다.</div>
</div>
""")

# ══════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════

with st.sidebar:
    default_symbol = str(saved_settings.get('last_symbol', '삼성전자'))
    default_start = pd.to_datetime(saved_settings.get('start_date', str(datetime.today().date() - timedelta(days=520)))).date()
    default_end = pd.to_datetime(saved_settings.get('end_date', str(datetime.today().date()))).date()
    st.markdown("### 🔍 시장 & 종목 선택")
    market_type = st.radio("시장 구분", ["통합", "KRX (한국거래소)", "NXT (대체거래소)", "US (미국주식)"], horizontal=True, index=0, help="통합: 자동 판독, KRX: 한국거래소 정규시장, NXT: 넥스트레이드 대체거래소 (삼성전자/SK하이닉스 등 국내대장주 포함), US: 미국 NASDAQ/NYSE 주식")
    
    # ── [고도화] 국내 및 미국 시총 상위 20 종목 이원화 드롭다운 배치 ──
    kr_top_20_stocks = [
        "선택 안함",
        "삼성전자 (005930)", "SK하이닉스 (000660)", "LG에너지솔루션 (373220)", "삼성바이오로직스 (207940)", "현대차 (005380)",
        "기아 (000270)", "셀트리온 (068270)", "KB금융 (055560)", "신한지주 (055550)", "POSCO홀딩스 (005490)",
        "네이버 NAVER (035420)", "삼성물산 (028260)", "현대모비스 (012330)", "삼성생명 (032830)", "하나금융지주 (086790)",
        "LG화학 (051910)", "메리츠금융 (138040)", "카카오 (035720)", "KT&G (033780)", "포스코퓨처엠 (003670)"
    ]
    us_top_20_stocks = [
        "선택 안함",
        "엔비디아 (NVDA)", "마이크로소프트 (MSFT)", "애플 (AAPL)", "구글 알파벳 (GOOGL)", "아마존 (AMZN)",
        "메타 페이스북 (META)", "테슬라 (TSLA)", "버크셔해서웨이 (BRK-B)", "일라이릴리 (LLY)", "브로드컴 (AVGO)",
        "ASML (ASML)", "TSMC (TSM)", "노보노디스크 (NVO)", "넷플릭스 (NFLX)", "AMD (AMD)",
        "코스트코 (COST)", "아이온큐 (IONQ)", "팔란티어 (PLTR)", "코인베이스 (COIN)", "슈퍼마이크로 (SMCI)"
    ]

    c_preset1, c_opt2 = st.columns(2)
    krx_choice = c_preset1.selectbox("국내 시총 상위 20", kr_top_20_stocks, index=0)
    nxt_choice = c_opt2.selectbox("미국 시총 상위 20", us_top_20_stocks, index=0)

    # 이전 서브 드롭다운 선택값 변경 실시간 감시
    if "prev_krx_choice" not in st.session_state:
        st.session_state.prev_krx_choice = "선택 안함"
    if "prev_nxt_choice" not in st.session_state:
        st.session_state.prev_nxt_choice = "선택 안함"

    preset_symbol = ""
    import re
    if krx_choice != "선택 안함" and krx_choice != st.session_state.prev_krx_choice:
        preset_symbol = re.search(r'\((.*?)\)', krx_choice).group(1)
        st.session_state.prev_krx_choice = krx_choice
        st.session_state.prev_nxt_choice = "선택 안함"
    elif nxt_choice != "선택 안함" and nxt_choice != st.session_state.prev_nxt_choice:
        preset_symbol = re.search(r'\((.*?)\)', nxt_choice).group(1)
        st.session_state.prev_nxt_choice = nxt_choice
        st.session_state.prev_krx_choice = "선택 안함"
    elif krx_choice != "선택 안함":
        preset_symbol = re.search(r'\((.*?)\)', krx_choice).group(1)
    elif nxt_choice != "선택 안함":
        preset_symbol = re.search(r'\((.*?)\)', nxt_choice).group(1)

    default_symbol_val = preset_symbol if preset_symbol else default_symbol
    user_input = st.text_input("종목명 / 티커 / 6자리 코드", value=default_symbol_val, help="예: 삼성전자, 005930, AAPL")
    convert_us_to_krw = st.toggle("해외주식 원화(KRW) 환산", value=True, help="실시간 환율(USD/KRW)을 반영하여 미국 주가를 원화로 자동 변환하여 분석합니다.")
    if st.session_state.watchlist:
        watch_choice = st.selectbox("워치리스트 불러오기", ["선택 안함"] + st.session_state.watchlist, index=0)
        if watch_choice != "선택 안함":
            user_input = watch_choice
    today = datetime.today().date()
    st.markdown("### 📅 기간 & 타임프레임")
    timeframe_opts = ["일봉", "주봉", "월봉", "년봉", "1분봉", "3분봉", "5분봉", "10분봉"]
    timeframe = st.selectbox("타임프레임", timeframe_opts, index=_settings_idx(timeframe_opts, saved_settings.get('timeframe', '일봉'), 0))
    
    # ── [고도화] 분봉(인트라데이) 제한에 맞춰 시작일 디폴트 및 달력 min_value 동적 제어 ──
    max_days = None
    if "분봉" in timeframe:
        if timeframe in ["1분봉", "3분봉"]:
            max_days = 6 # 최대 7일 (오늘 포함 0~6일 전)
            st.sidebar.warning("⚠️ 1분봉/3분봉은 야후 정책상 최근 7일 이내만 조회 가능합니다. 달력 범위가 자동으로 제한됩니다.")
        else: # 5분봉, 10분봉
            max_days = 58 # 최대 60일 (오늘 포함 0~58일 전)
            st.sidebar.warning("⚠️ 5분봉/10분봉은 야후 정책상 최근 60일 이내만 조회 가능합니다. 달력 범위가 자동으로 제한됩니다.")
            
        earliest_allowed = datetime.today().date() - timedelta(days=max_days)
        if default_start < earliest_allowed:
            default_start = earliest_allowed
            
    min_val_allowed = (datetime.today().date() - timedelta(days=max_days)) if max_days is not None else None
    
    start_date = st.date_input("시작일", value=default_start, min_value=min_val_allowed)
    end_date = st.date_input("종료일", value=default_end)
    if start_date > end_date:
        st.error("시작일은 종료일보다 늦을 수 없습니다.")
        st.stop()
    compact_mode = st.toggle("모바일/소형화 모드", value=bool(saved_settings.get('compact_mode', False)))
    drag_boxes_mode = st.toggle(
        "차트 박스 마우스 이동 모드",
        value=bool(saved_settings.get('drag_boxes_mode', True)),
        help="켜면 모든 Plotly 차트의 풍선도움말/박스(annotation)를 마우스로 잡아 이동할 수 있습니다."
    )
    persist_box_positions = st.toggle(
        "이동한 박스 위치 저장 유지",
        value=bool(saved_settings.get('persist_box_positions', True)),
        help="켜면 마우스로 옮긴 박스 위치와 차트 확대/이동 범위를 브라우저 localStorage에 자동 저장하고 새로고침/다음 실행 때 복원합니다."
    )
    chart_scroll_zoom_enabled = st.toggle(
        "마우스 휠 차트 확대 허용",
        value=bool(saved_settings.get('chart_scroll_zoom_enabled', False)),
        help="꺼두면 페이지 스크롤 중 차트가 확대/축소되지 않습니다. 확대는 Plotly 툴바의 확대/박스줌으로 할 수 있습니다."
    )
    lock_chart_positions = st.toggle(
        "저장 후 전체 위치 고정",
        value=bool(saved_settings.get('lock_chart_positions', False)),
        help="박스/말풍선 위치와 차트 확대·이동 범위를 저장한 뒤 켜면, 저장된 상태를 복원하고 박스 이동·차트 확대·휠 줌을 잠급니다."
    )
    group_select_mode = st.toggle(
        "전체 차트 박스 범위선택 모드",
        value=bool(saved_settings.get('group_select_mode', False)),
        help="차트 위 주황색 버튼이 보이지 않거나 매번 누르기 번거로울 때 켜세요. 모든 차트에서 바로 사각형 드래그로 박스들을 범위 선택할 수 있습니다."
    )
    reset_saved_box_positions = st.button("🧹 저장된 차트 박스/확대 위치 전체 초기화", use_container_width=True)
    st.caption("💡 그룹 이동: 각 차트 바로 위의 주황색 `□ 박스 범위선택` 버튼을 누른 뒤, 차트 위에서 박스들을 사각형으로 드래그 선택하거나 `우측박스 전체선택`을 누르세요.")
    if reset_saved_box_positions:
        clear_all_saved_chart_box_positions()
        st.success("브라우저에 저장된 모든 차트 박스 위치를 초기화했습니다. 차트를 새로고침하면 기본 위치로 돌아갑니다.")
    st.session_state["drag_boxes_mode"] = drag_boxes_mode
    st.session_state["persist_box_positions"] = persist_box_positions
    st.session_state["chart_scroll_zoom_enabled"] = chart_scroll_zoom_enabled
    st.session_state["lock_chart_positions"] = lock_chart_positions
    st.session_state["group_select_mode"] = group_select_mode
    with st.expander("📱 모바일에서 접속하기", expanded=False):
        render_mobile_access_panel()
    st.markdown("### 🖥 메인 차트 옵션 (최신 트렌드 기법)")
    candle_type_opts = ["기본 캔들", "중공 캔들", "하이킨아시 캔들", "OHLC 바", "라인 차트", "Baseline 차트", "EMA 리본 차트"]
    candle_type = st.selectbox("차트/캔들 유형", candle_type_opts, index=_settings_idx(candle_type_opts, saved_settings.get('candle_type', '기본 캔들'), 0), help="기본=정밀 가격, 중공=양봉 체력, 하이킨아시=노이즈 제거, Baseline=VWMA 기준 상/하방, EMA 리본=추세 압축/확산 확인")
    
    copt1, copt2 = st.columns(2)
    show_main_bb = copt1.checkbox("볼린저", value=bool(saved_settings.get('show_main_bb', True)))
    show_main_sr = copt1.checkbox("지지/저항", value=bool(saved_settings.get('show_main_sr', True)))
    show_main_vp = copt1.checkbox("매물대", value=bool(saved_settings.get('show_main_vp', True)))
    show_main_supertrend = copt1.checkbox("SuperTrend", value=bool(saved_settings.get('show_main_supertrend', True)))
    show_main_pivot = copt2.checkbox("피봇", value=bool(saved_settings.get('show_main_pivot', True)))
    show_main_labels = copt2.checkbox("우측 라벨", value=bool(saved_settings.get('show_main_labels', True)))
    show_main_squeeze = copt2.checkbox("Squeeze Momentum", value=bool(saved_settings.get('show_main_squeeze', True)))
    show_main_ichimoku = copt2.checkbox("일목 구름대", value=bool(saved_settings.get('show_main_ichimoku', True)))
    show_main_keltner = copt1.checkbox("Keltner Channel", value=bool(saved_settings.get('show_main_keltner', True)), help="볼린저와 함께 변동성 스퀴즈·추세 채널을 판단합니다.")
    show_main_donchian = copt1.checkbox("Donchian 돌파선", value=bool(saved_settings.get('show_main_donchian', True)), help="20봉 신고가/신저가 돌파·이탈 기준선입니다.")
    show_main_avwap = copt2.checkbox("Anchored VWAP", value=bool(saved_settings.get('show_main_avwap', True)), help="최근 핵심 변곡점 기준 평균 매집/매물 단가입니다.")
    show_main_psar = copt2.checkbox("Parabolic SAR", value=bool(saved_settings.get('show_main_psar', True)), help="추세 추종형 스탑·리버스 점 표시입니다.")
    show_main_zlema = copt1.checkbox("ZLEMA/T3/VWMA", value=bool(saved_settings.get('show_main_zlema', True)), help="제로래그 추세선·T3·거래량가중선을 추가해 최신 추세 추적을 강화합니다.")
    show_main_chandelier = copt2.checkbox("Chandelier ATR 스탑", value=bool(saved_settings.get('show_main_chandelier', True)), help="ATR 기반 추세 스탑/익절 방어선을 표시합니다.")
    show_main_cpr = copt2.checkbox("CPR 중심가", value=bool(saved_settings.get('show_main_cpr', True)), help="전일 중심가/가치영역을 표시해 당일 매수·매도 기준을 세웁니다.")

    st.markdown("### 🎓 엘리트강사 이론 적용")
    elite_priority_mode = st.toggle("엘리트강사 이론 1순위 적용", value=bool(saved_settings.get('elite_priority_mode', False)), help="추세·거래량·눌림/돌파·지지/손절 중심의 엘리트형 기술적 분석 모델을 최종 투자판단에 우선 반영합니다.")
    elite_strictness = st.slider("엘리트 신호 엄격도", 1, 3, int(saved_settings.get('elite_strictness', 2)), 1, help="1=완화, 2=표준, 3=엄격. 엄격할수록 거래량/정배열/손익비 조건을 더 강하게 요구합니다.")
    with st.expander("📘 엘리트 이론 로직 요약", expanded=False):
        st.caption("YouTube 원본 전체를 직접 복제한 것이 아니라, 사용자가 지정한 채널의 기술적 분석 방향을 추세·거래량·눌림·지지/손절 중심으로 앱 로직화한 것입니다. 아래 표를 보고 빠진 규칙이 있으면 알려주세요.")
        st.dataframe(pd.DataFrame(ELITE_THEORY_LOGIC_ROWS), use_container_width=True, hide_index=True)

    st.markdown("### 🧬 피보나치 옵션")
    dominant_lookback = st.slider("메인 스윙 탐색 길이", 120, 520, int(saved_settings.get('dominant_lookback', 260)), 20)
    recent_lookback = st.slider("최근 스윙 탐색 길이", 40, 180, int(saved_settings.get('recent_lookback', 90)), 10)
    pattern_lookback = st.slider("패턴 탐지 길이", 80, 220, int(saved_settings.get('pattern_lookback', 140)), 20)
    pattern_max_age = st.slider("패턴 최신성 기준(봉)", 10, 60, int(saved_settings.get('pattern_max_age', 30)), 5)
    show_expired_patterns = st.checkbox("만료/소진 패턴도 표시", value=bool(saved_settings.get('show_expired_patterns', False)))
    st.markdown("### 💼 내 투자 정보")
    hold_qty = st.number_input("보유 수량", min_value=0, value=int(saved_settings.get('hold_qty', 0)), step=1)
    avg_price = st.number_input("평단가", min_value=0.0, value=float(saved_settings.get('avg_price', 0.0)), step=100.0)
    st.markdown("### 🔎 스캐너 옵션")
    enable_scanner = st.checkbox("KRX 스캐너 활성화", value=bool(saved_settings.get('enable_scanner', False)))
    scan_market_opts = ["전체", "KOSPI", "KOSDAQ"]
    scan_market = st.selectbox("스캔 시장", scan_market_opts, index=_settings_idx(scan_market_opts, saved_settings.get('scan_market', '전체'), 0))
    scan_limit = st.slider("스캔 종목 수", 10, 80, int(saved_settings.get('scan_limit', 20)), 10)
    scan_btn = st.button("🔎 스캔 실행", use_container_width=True)
    st.markdown("### ⭐ 워치리스트 / 설정")
    w1, w2 = st.columns(2)
    add_watch_btn = w1.button("현재 종목 추가", use_container_width=True)
    clear_watch_btn = w2.button("워치리스트 비우기", use_container_width=True)
    if st.session_state.watchlist:
        rm_choice = st.selectbox("워치리스트 개별 삭제", ["선택 안함"] + st.session_state.watchlist, index=0, key="watch_rm_choice")
        if st.button("선택 종목 삭제", use_container_width=True, key="watch_rm_btn") and rm_choice != "선택 안함":
            wl = [x for x in st.session_state.watchlist if x != rm_choice]
            st.session_state.watchlist = wl
            save_watchlist(wl)
            st.success(f"'{rm_choice}' 을(를) 워치리스트에서 삭제했습니다.")
            st.rerun()
    s1, s2 = st.columns(2)
    save_settings_btn = s1.button("설정 저장", use_container_width=True)
    reset_settings_btn = s2.button("설정 초기화", use_container_width=True)
    run_btn = st.button("▶ 분석 실행", type="primary", use_container_width=True)
    if add_watch_btn:
        wl = normalize_watchlist(st.session_state.watchlist + [user_input])
        st.session_state.watchlist = wl
        save_watchlist(wl)
        st.success("워치리스트에 저장했습니다.")
    if clear_watch_btn:
        st.session_state.watchlist = []
        save_watchlist([])
        st.info("워치리스트를 비웠습니다.")
    current_settings = {
        'last_symbol': user_input, 'start_date': str(start_date), 'end_date': str(end_date),
        'timeframe': timeframe, 'compact_mode': compact_mode, 'drag_boxes_mode': drag_boxes_mode, 'persist_box_positions': persist_box_positions, 'chart_scroll_zoom_enabled': chart_scroll_zoom_enabled, 'lock_chart_positions': lock_chart_positions, 'group_select_mode': group_select_mode, 'show_main_bb': show_main_bb,
        'show_main_sr': show_main_sr, 'show_main_vp': show_main_vp, 'show_main_pivot': show_main_pivot,
        'show_main_labels': show_main_labels, 'elite_priority_mode': elite_priority_mode, 'elite_strictness': elite_strictness,
        'dominant_lookback': dominant_lookback,
        'recent_lookback': recent_lookback, 'pattern_lookback': pattern_lookback,
        'pattern_max_age': pattern_max_age, 'show_expired_patterns': show_expired_patterns,
        'hold_qty': hold_qty, 'avg_price': avg_price, 'enable_scanner': enable_scanner,
        'scan_market': scan_market, 'scan_limit': scan_limit,
        'candle_type': candle_type, 'show_main_supertrend': show_main_supertrend, 'show_main_squeeze': show_main_squeeze, 'show_main_ichimoku': show_main_ichimoku, 'show_main_keltner': show_main_keltner, 'show_main_donchian': show_main_donchian, 'show_main_avwap': show_main_avwap, 'show_main_psar': show_main_psar,
        'show_main_zlema': show_main_zlema, 'show_main_chandelier': show_main_chandelier, 'show_main_cpr': show_main_cpr,
        'market_type': market_type, 'krx_choice': krx_choice, 'nxt_choice': nxt_choice, 'convert_us_to_krw': convert_us_to_krw,
    }
    if save_settings_btn:
        if save_user_settings(current_settings):
            st.success("현재 설정을 저장했습니다.")
    if reset_settings_btn:
        save_user_settings({})
        st.info("저장된 설정을 초기화했습니다.")

# ══════════════════════════════════════════════════════════════════════
# DATA LOAD
# ══════════════════════════════════════════════════════════════════════

query_key = (user_input.strip(), str(start_date), str(end_date))
if run_btn or st.session_state.last_query_key != query_key or st.session_state.raw_data.empty:
    with st.spinner("데이터 수집 및 정규화 중..."):
        raw, meta = download_price_data(user_input.strip(), start_date, end_date, market_type=market_type, timeframe=timeframe)
        st.session_state.raw_data = raw.copy()
        st.session_state.meta = meta.copy()
        st.session_state.last_query_key = query_key

raw_data = st.session_state.raw_data.copy()
meta = st.session_state.meta.copy()

if scan_btn and enable_scanner:
    krx_scan_df = load_krx_stocks()
    if krx_scan_df is not None and not krx_scan_df.empty and FDR_AVAILABLE:
        target = krx_scan_df.copy()
        if scan_market != "전체":
            target = target[target['Market'].astype(str).str.contains(scan_market, na=False)]
        target = target.head(scan_limit)
        results = []
        with st.sidebar:
            prog = st.progress(0)
            status_box = st.empty()
        for i, (_, row) in enumerate(target.iterrows(), start=1):
            status_box.caption(f"스캔 중: {row.get('Name','')} ({i}/{len(target)})")
            res = score_symbol_scanner(row, start_date, end_date)
            if res is not None:
                results.append(res)
            prog.progress(int(i / max(len(target), 1) * 100))
        status_box.empty()
        prog.empty()
        st.session_state.scanner_results = pd.DataFrame(results).sort_values('종합점수', ascending=False).reset_index(drop=True) if results else pd.DataFrame()
        st.session_state.scanner_meta = {"market": scan_market, "limit": scan_limit, "from": str(start_date), "to": str(end_date)}
    else:
        st.session_state.scanner_results = pd.DataFrame()
        st.session_state.scanner_meta = {"error": "스캐너 실행 불가"}

if raw_data.empty:
    st.error("데이터를 불러오지 못했습니다. 종목명/티커를 확인하거나 조회 기간을 조정해 주세요.")
    st.stop()

# ── [고도화] 시계열 데이터 시간대(Timezone) 유실/불일치 에러 원천 차단 ──
try:
    if raw_data.index.tz is not None:
        raw_data.index = raw_data.index.tz_localize(None)
except Exception:
    pass

raw_data = raw_data.loc[(raw_data.index >= pd.Timestamp(start_date)) & (raw_data.index <= pd.Timestamp(end_date) + pd.Timedelta(days=1))].copy()
if raw_data.empty or len(raw_data) < 60:
    st.error("데이터가 부족합니다. 조회 기간을 더 넓혀 주세요.")
    st.stop()

is_kr = bool(meta.get("is_kr", False))

usd_krw_rate = 1.0
if not is_kr and convert_us_to_krw:
    usd_krw_rate = fetch_usd_krw_rate()
    unit = "" # 원화 환산 시 단위 중복 표기 방지용 빈값 설정
    st.sidebar.info(f"💵 적용 환율: 1 USD = {usd_krw_rate:,.2f} 원")
else:
    unit = "원" if is_kr else "$"

# 세션 상태에 저장하여 fmt_price에서 실시간 호출
st.session_state["is_kr"] = is_kr
st.session_state["convert_us_to_krw"] = convert_us_to_krw
st.session_state["usd_krw_rate"] = usd_krw_rate

display_name = meta.get("display_name") or user_input.strip()
df = resample_data(raw_data, timeframe)
if len(df) < 40:
    st.error("선택한 타임프레임에서 봉 수가 부족합니다. 기간을 늘려 주세요.")
    st.stop()

# ── [고도화] 데이터 수집의 정확한 최근 시점 타임스탬프 글로벌 정의 (실시간 수집 시각 초정밀 반영) ──
last_bar_dt_global = df.index[-1]
from datetime import datetime as dt_now
local_now_str = dt_now.now().strftime("%Y-%m-%d %H:%M")

if isinstance(last_bar_dt_global, pd.Timestamp):
    if timeframe in ["5m", "15m", "30m", "1h"]:
        time_str = last_bar_dt_global.strftime("%Y-%m-%d %H:%M")
    else:
        # 일봉/주봉/월봉의 경우, 캔들의 원래 날짜와 실제 실시간 데이터 조회 수집 시점(몇시 몇분)을 상호보완적으로 정밀하게 병기합니다!
        time_str = f"{last_bar_dt_global.strftime('%Y-%m-%d')} | 실시간 갱신: {local_now_str}"
else:
    time_str = f"{str(last_bar_dt_global)} (실시간 갱신: {local_now_str})" 

# ══════════════════════════════════════════════════════════════════════
# ANALYSIS
# ══════════════════════════════════════════════════════════════════════

ind = compute_indicators_upgraded(df)
if is_kr and meta.get("kr_code"):
    try:
        inv_df = get_investor_data_naver(meta.get("kr_code"), df.index[0].strftime("%Y-%m-%d"), df.index[-1].strftime("%Y-%m-%d"))
        if inv_df is not None and not inv_df.empty:
            ind["foreign_net"] = inv_df["foreign_net"].reindex(df.index, fill_value=0)
            ind["institution_net"] = inv_df["institution_net"].reindex(df.index, fill_value=0)
            ind["individual_net"] = inv_df["individual_net"].reindex(df.index, fill_value=0)
    except Exception:
        pass

regime = market_regime_enhanced(ind)
fund_symbol = (resolve_kr_candidates(meta.get("kr_code", ""), meta.get("kr_market", ""))[0] if (is_kr and meta.get("kr_code")) else meta.get("download_symbol", user_input.strip()))
fundamentals = load_fundamentals(fund_symbol)
factors = factor_scores(ind, fundamentals)
main_swing = find_krx_swing(df, lookback=dominant_lookback, mode="dominant", is_kr=is_kr)
recent_swing = find_krx_swing(df, lookback=recent_lookback, mode="recent", is_kr=is_kr)
main_fib = build_fib_package(main_swing)
recent_fib = build_fib_package(recent_swing)
if main_fib is None:
    st.error("피보나치 메인 스윙 계산 실패. 기간을 늘리거나 다른 종목으로 시도해 주세요.")
    st.stop()

last = float(ind["close"].iloc[-1])
prev = float(ind["close"].iloc[-2]) if len(ind["close"]) >= 2 else last
change_pct = (last / prev - 1) * 100 if prev else 0.0
current_ratio = (last - main_fib["low"]) / (main_fib["range"] + 1e-9)
current_ratio_100 = current_ratio * 100
zone = locate_price_zone(main_fib["levels"], last)
if zone["state"] == "inside":
    zone_label = f"Fib {zone['lower'][0]:.3f} ~ {zone['upper'][0]:.3f}"
elif zone["state"] == "above_range":
    zone_label = "1.000 상단 확장 구간"
else:
    zone_label = "0.000 하단 테스트 구간"
trend_ctx = analyze_trend_context(ind, last)
level_table, confluence, touch_map = build_level_table(df, ind, main_fib, recent_fib, last)
trade_plan = build_trade_plan(ind, main_fib, level_table, hold_qty=hold_qty, avg_price=avg_price)
scenario = build_scenarios(ind, main_fib, trade_plan, factors, regime)
alerts = build_alerts(ind, regime, trade_plan, main_fib, level_table)
flow_div = detect_flow_divergence(ind)
if flow_div.get("available") and flow_div.get("type") in ["bearish", "bullish", "turning_positive"]:
    sev = flow_div.get("severity", "info")
    icon = "⚠️" if sev == "warn" else "✅" if sev == "ok" else "ℹ️"
    alerts.append((sev, icon, flow_div.get("message", "")))

flow_5_foreign = float(ind["foreign_net"].tail(5).sum())
flow_5_institution = float(ind["institution_net"].tail(5).sum())
flow_has_data = float(ind["foreign_net"].abs().sum() + ind["institution_net"].abs().sum()) > 0
_smart5 = flow_5_foreign + flow_5_institution
if not flow_has_data: flow_bias = "수급 데이터 없음"
elif _smart5 > 0: flow_bias = "순유입 우위"
elif _smart5 < 0: flow_bias = "순유출 우위"
else: flow_bias = "중립"

commentary_sections = build_fib_commentary(df, ind, main_fib, recent_fib, level_table, confluence, trade_plan, unit)
fib_score = fib_position_score(current_ratio)
fund_risk_adj = compute_fundamental_risk_adjustment(fundamentals)
analysis_reliability = assess_analysis_reliability(raw_data, df, ind, meta, fundamentals, flow_has_data)
base_final_score = factors["total"] * 0.55 + fib_score * 0.22 + regime["trend_score"] * 4.5 + (8 if trade_plan["signal_grade"] == "A" else 4 if trade_plan["signal_grade"] == "B" else 0)
elite_model = compute_elite_priority_model(df, ind, main_fib, trade_plan, flow_has_data, flow_bias, strictness=int(elite_strictness))
elite_breakdown_rows = compute_elite_technique_breakdown(df, ind, main_fib, trade_plan, flow_has_data, flow_bias)
elite_breakdown_rows.extend(compute_elite_supplementary_rows(df, ind))

# 금일/현재 대응 결론: 앱의 최우선 목적(추매/매도/관망)을 상단에 명확히 표시
if elite_priority_mode and elite_model.get("strong_buy"):
    today_decision = {"action": "금일 추매/매수 검토", "grade": "긴급 매수관찰", "status": "good", "reason": ", ".join(elite_model.get("buy_points", [])[:2]) or "엘리트 복합 매수조건 충족"}
elif elite_priority_mode and elite_model.get("strong_sell"):
    today_decision = {"action": "금일 매도/손절 우선", "grade": "긴급 방어", "status": "bad", "reason": ", ".join(elite_model.get("sell_points", [])[:2]) or "엘리트 복합 위험조건 충족"}
elif trade_plan["signal_grade"] in ["A", "B"] and scenario["bull_prob"] > scenario["bear_prob"] + 8 and analysis_reliability["score"] >= 65:
    today_decision = {"action": "눌림 확인 후 분할매수", "grade": "매수대기", "status": "good", "reason": trade_plan["tactical"]}
elif trade_plan["signal_grade"] in ["D"] or scenario["bear_prob"] > scenario["bull_prob"] + 8:
    today_decision = {"action": "신규매수 금지·방어", "grade": "매도/관망", "status": "bad", "reason": "하락 시나리오 또는 지지 이탈 리스크 우세"}
else:
    today_decision = {"action": "관망", "grade": "확인 대기", "status": "warn", "reason": "매수/매도 우위가 충분히 강하지 않습니다."}

# 신뢰도가 낮은 분석은 과도한 매수등급을 방지하고, 펀더멘털 과열/취약은 점수에 직접 반영
reliability_penalty = max(0.0, (70.0 - analysis_reliability["score"]) * 0.18)
if elite_priority_mode:
    # 엘리트강사 이론 1순위 모드: 기존 종합점수보다 엘리트 모델을 더 크게 반영
    blended_score = base_final_score * 0.35 + elite_model["score"] * 0.65
else:
    blended_score = base_final_score
final_score = round(float(np.clip(blended_score + fund_risk_adj["adj"] - reliability_penalty, 0, 100)), 1)
investment_rating = build_investment_rating(final_score, trade_plan, scenario, flow_div)
if elite_priority_mode:
    if elite_model.get("strong_buy"):
        investment_rating = {"grade": "엘리트 강력매수", "eng": "Elite Buy", "desc": "엘리트 우선모드: 추세·거래량·모멘텀·손익비가 동시에 매수 조건을 충족했습니다."}
    elif elite_model.get("strong_sell"):
        investment_rating = {"grade": "엘리트 방어/매도", "eng": "Elite Sell", "desc": "엘리트 우선모드: 지지 이탈·거래량·모멘텀 악화가 겹쳐 방어가 우선입니다."}
if fund_risk_adj.get("reasons"):
    alerts.append(("info", "🏦", "펀더멘털 보정: " + ", ".join(fund_risk_adj["reasons"][:3])))
if analysis_reliability.get("warnings"):
    alerts.append(("warn" if analysis_reliability["score"] < 70 else "info", "🔎", "분석 신뢰도 점검: " + ", ".join(analysis_reliability["warnings"][:2])))
if elite_priority_mode:
    alerts.append(("ok" if elite_model['score'] >= 65 else "warn" if elite_model['score'] >= 48 else "hot", "🎓", f"엘리트 우선모드: {elite_model['grade']} / {elite_model['action']} / 점수 {elite_model['score']:.0f}"))

# ── [HTS 고도화] 복합 적정주가 선행 계산 및 글로벌 정의 ──
global_fair_val = np.nan
global_fair_low = np.nan
global_fair_high = np.nan
global_valuation_model_df = None
global_valuation_models_list = []
global_valuation_err_reason = "데이터 없음"

global_val_data = fetch_company_fundamentals(fund_symbol)
if global_val_data.get("available"):
    g_info = global_val_data.get("info", {}) or {}
    g_m = extract_metrics(global_val_data, last)
    g_peers = infer_overseas_peers(fund_symbol, g_info)
    g_peer_df = fetch_peer_snapshot(tuple(g_peers))
    global_valuation = compute_fair_value_models(g_m, g_peer_df, is_kr)
    if global_valuation.get("available"):
        global_fair_val = float(global_valuation.get("fair_value", np.nan))
        global_fair_low = float(global_valuation.get("fair_low", np.nan))
        global_fair_high = float(global_valuation.get("fair_high", np.nan))
        global_valuation_model_df = global_valuation.get("models")
        global_valuation_models_list = global_valuation.get("models").to_dict("records") if global_valuation.get("models") is not None else []
    else:
        global_valuation_err_reason = global_valuation.get("reason", "적정주가 계산 실패")

    # ── [HTS 고도화] 복합 적정주가, 1차 목표가, 절대 방어선 산출 근거 및 실시간 정성 평가 텍스트 빌드 ──
    atr_val = float(ind["atr"].iloc[-1])
    last_close_val = float(ind["close"].iloc[-1])
    r1_val = float(trade_plan["resist1"])
    s1_val = float(trade_plan["support1"])
    last_open_val = float(df["Open"].iloc[-1])
    last_high_val = float(df["High"].iloc[-1])
    last_low_val = float(df["Low"].iloc[-1])

    # 1. 복합 적정주가 산출근거 및 평가
    fair_help_txt = ""
    if np.isfinite(global_fair_val):
        fair_help_txt = f"🎯 복합 적정주가: **{fmt_price(global_fair_val)}{unit}** (현재가 대비 여력: **{((global_fair_val/last_close_val)-1)*100:+.1f}%**)\n\n"
        fair_help_txt += "#### 📊 1. 산출 공식 및 수치 대입 근거\n"
        fair_help_txt += "동종업계 상대가치 모델 4종과 내재가치 평가(DCF) 모델을 가중평균하여 시장 합의 가격을 계산합니다.\n"
        fair_help_txt += "공식: `복합적정가` = `(∑ (적정주가 × 가중치)) / (∑ 가중치)`\n\n"
        
        for idx, r_item in enumerate(global_valuation_models_list):
            m_name = r_item.get("models", r_item.get("모델", ""))
            m_val = float(r_item.get("적정주가", 0))
            m_wt = float(r_item.get("가중치", 0))
            m_hyp = r_item.get("핵심가정", "")
            m_note = r_item.get("비고", "정상 반영")
            
            fair_help_txt += f"- **{m_name} 모델** (가중치: {m_wt*100:.1f}%)\n"
            fair_help_txt += f"  - 산출 공식/가정: {m_hyp}\n"
            fair_help_txt += f"  - 산출 주가: **{fmt_price(m_val)}{unit}** ({m_note})\n\n"
        
        fair_help_txt += "#### 🧠 2. 현재 수치 기반 실시간 정성 평가\n"
        if global_fair_val > last_close_val * 1.15:
            fair_help_txt += "🟢 **[평가: 저평가(Under-valued)]** 현재 주가는 기업의 내재가치 및 해외 동종업계 대비 **의미 있게 저평가**된 구간입니다. 장기적 성장이 담보된다면 분할 매수를 통한 가치 투자가 적합한 시점입니다."
        elif global_fair_val < last_close_val * 0.85:
            fair_help_txt += "🔴 **[평가: 고평가(Over-valued)]** 현재 주가는 시장 기대를 선반영하여 **밸류에이션상 다소 과열**된 고평가 구간에 있습니다. 무리한 비중 확대를 경계하고, 기술적 이평선 이탈 유무를 체크하는 리스크 관리가 필요합니다."
        else:
            fair_help_txt += "🟡 **[평가: 적정가(Fairly-valued)]** 현재 주가는 시장의 계량 모델 평균치에 **합리적으로 수렴**한 적정 가격권에 존재합니다. 장기 가치평가보다는 단기 차트 모멘텀과 수급 흐름 위주의 대응이 더 효율적입니다."
    else:
        fair_help_txt = f"적정주가 계산 불가: {global_valuation_err_reason}. 데이터가 부족하여 적정주가를 계산할 수 없습니다."

    # 2. 1차 목표가 산출근거 및 평가
    target1_help_txt = f"🎯 1차 목표가: **{fmt_price(trade_plan['target1'])}{unit}** (기대 수익률: **+{((trade_plan['target1']/last_close_val)-1)*100:.1f}%**)\n\n"
    target1_help_txt += "#### 📊 1. 산출 공식 및 수치 대입 근거\n"
    target1_help_txt += "현재 가격 바로 위에 위치한 매물대 저항선(Resist 1)을 기본 목표치로 설정하며, 현재가가 이미 저항선 이상인 경우 변동성(ATR) 버퍼를 반영하여 산출합니다.\n"
    target1_help_txt += f"- 현재 가격 (`price`) = **{fmt_price(last_close_val)}{unit}**\n"
    target1_help_txt += f"- 매물대 1차 저항 (`r1`) = **{fmt_price(r1_val)}{unit}**\n"
    target1_help_txt += f"- 시장 변동성 지표 (`ATR`) = **{fmt_price(atr_val)}{unit}**\n\n"
    if r1_val > last_close_val:
        target1_help_txt += f"공식 적용: `target1` = `r1` = **{fmt_price(r1_val)}{unit}**\n"
        target1_help_txt += "  *(현재가가 저항대 아래에 있어, 저항대 매물 소화를 1차 목표가로 선정)*\n\n"
    else:
        target1_help_txt += f"공식 적용: `target1` = `max(price + ATR × 1.5, r1)`\n"
        target1_help_txt += f"  - 대입 연산: `max({last_close_val} + {atr_val} × 1.5, {r1_val})` = **{fmt_price(trade_plan['target1'])}{unit}**\n"
        target1_help_txt += "  *(현재가가 이미 1차 저항선 이상이므로, 변동성 1.5배 상승 버퍼를 추가 가산)*\n\n"
    
    target1_help_txt += "#### 🧠 2. 현재 수치 기반 실시간 정성 평가\n"
    if trade_plan['rr1'] >= 1.2:
        target1_help_txt += f"🟢 **[평가: 손익비 우수]** 1차 목표가 대비 예상 손익비가 **{trade_plan['rr1']:.2f}:1**로 리스크 대비 기대수익이 매우 유리한 진입 구간입니다. 목표가 도달 시 50% 분할 익절을 준비하십시오."
    else:
        target1_help_txt += f"🟡 **[평가: 손익비 타이트]** 예상 손익비가 **{trade_plan['rr1']:.2f}:1**로 리스크 대비 먹을 폭이 다소 작습니다. 무리한 추격 매수를 지양하고, 최대한 평단가를 낮춰 진입하는 전략이 유효합니다."

    # 3. 절대 방어선 산출근거 및 평가
    stop_help_txt = f"🛡️ 절대 방어선 (손절가): **{fmt_price(trade_plan['stop'])}{unit}** (현재가 대비 괴리율: **{((trade_plan['stop']/last_close_val)-1)*100:.1f}%**)\n\n"
    stop_help_txt += "#### 📊 1. 산출 공식 및 수치 대입 근거\n"
    stop_help_txt += "자산 보존을 위해 1차 지지 매물대($S_1$) 하단과 변동성(ATR) 배수 버퍼 중 더 하단에 위치한 강력한 가격선(더 보수적인 최솟값)을 선택합니다.\n"
    stop_help_txt += f"- 현재 가격 = **{fmt_price(last_close_val)}{unit}**\n"
    stop_help_txt += f"- 매물대 1차 지지 (`s1`) = **{fmt_price(s1_val)}{unit}**\n"
    stop_help_txt += f"- 변동성 지표 (`ATR`) = **{fmt_price(atr_val)}{unit}**\n\n"
    stop_help_txt += "공식: `stop` = `min(s1 - ATR × 0.55, price - ATR × 1.2)`\n"
    stop_help_txt += f"  - 버퍼 1 (지지선 기준): `{s1_val} - {atr_val} × 0.55` = **{fmt_price(s1_val - atr_val * 0.55)}{unit}**\n"
    stop_help_txt += f"  - 버퍼 2 (변동성 기준): `{last_close_val} - {atr_val} × 1.2` = **{fmt_price(last_close_val - atr_val * 1.2)}{unit}**\n"
    stop_help_txt += f"  - 최종 결정값: `min({s1_val - atr_val * 0.55:.2f}, {last_close_val - atr_val * 1.2:.2f})` = **{fmt_price(trade_plan['stop'])}{unit}**\n\n"

    stop_help_txt += "#### 🧠 2. 현재 수치 기반 실시간 정성 평가\n"
    stop_help_txt += f"🚨 **[경고 기준]** 주가가 하락하여 **{fmt_price(trade_plan['stop'])}{unit}**을 일시적으로 터치하는 노이즈가 아닌, **종가 기준으로 이 탈출선을 확정 이탈할 시** 상승 시나리오가 완전히 붕괴된 것으로 판단합니다. 기계적으로 전량 손절 또는 강력한 비중 축소를 단행하여 리스크를 회피하십시오."

    # 4. 금일 현재 대응 도움말 및 평가
    decision_help_txt = f"🧭 금일 현재 대응 판정: **{today_decision['action']}**\n\n"
    decision_help_txt += "#### 📊 1. 종합 기술분석 점수 산출 공식\n"
    decision_help_txt += "공식: `Score` = `Factor Score × 0.55` + `Fib Score × 0.22` + `Trend Score × 4.5` + `Signal Bonus` + `Fund Adj` - `Penalty`\n\n"
    decision_help_txt += f"- 멀티팩터 계량 모멘텀 점수 (`Factor Score`) = **{factors['total']:.1f} 점** (가중치 55%)\n"
    decision_help_txt += f"- 피보나치 비율 위치 점수 (`Fib Score`) = **{fib_score:.1f} 점** (가중치 22%)\n"
    decision_help_txt += f"- 시장 추세 강도 점수 (`Trend Score`) = **{regime['trend_score']:.1f} 점** (가중치 4.5배)\n"
    decision_help_txt += f"- 매매 신호 등급 보너스 (`Signal Bonus`) = **{(8 if trade_plan['signal_grade'] == 'A' else 4 if trade_plan['signal_grade'] == 'B' else 0):.1f} 점**\n"
    decision_help_txt += f"- 펀더멘털 위험도 보정치 (`Fund Adj`) = **{fund_risk_adj['adj']:.1f} 점**\n"
    decision_help_txt += f"- 데이터 분석 신뢰도 감점 (`Reliability Penalty`) = **-{reliability_penalty:.1f} 점**\n\n"
    decision_help_txt += f"**대입 계산:** `{factors['total']:.1f} × 0.55` + `{fib_score:.1f} × 0.22` + `{regime['trend_score']:.1f} × 4.5` + `{(8 if trade_plan['signal_grade'] == 'A' else 4 if trade_plan['signal_grade'] == 'B' else 0)}` + `{fund_risk_adj['adj']}` - `{reliability_penalty:.1f}` = **{final_score:.1f} 점** (최종 점수)\n\n"
    
    decision_help_txt += "#### 🧠 2. 현재 수치 기반 실시간 정성 평가\n"
    if today_decision['status'] == 'good':
        decision_help_txt += f"🟢 **[평가: 매수 관찰 우세]** 종합 점수가 **{final_score:.1f}점**으로 강한 지지력과 추세 에너지가 확인됩니다. 눌림 시 분할 매수를 검토하기에 아주 적합한 매수 우위 장세입니다."
    elif today_decision['status'] == 'bad':
        decision_help_txt += f"🔴 **[평가: 리스크 경보 발령]** 종합 점수가 **{final_score:.1f}점**으로 지지 붕괴 또는 강한 하락 가속 모멘텀이 포착되었습니다. 절대 신규 매입을 금지하고 비중 축소 위주로 계좌를 방어하십시오."
    else:
        decision_help_txt += f"🟡 **[평가: 중립/관망]** 종합 점수가 **{final_score:.1f}점**으로 추세의 탄력과 지지력이 팽팽히 대치하는 수렴 상태입니다. 상단 저항선 돌파 또는 하단 지지선 재지지를 확인할 때까지 관망 대응이 타당합니다."

    # 5. AI 종합 투자 의견 도움말 및 평가
    ai_rating_help_txt = f"💡 AI 종합 투자 의견: **{investment_rating['grade']}**\n\n"
    ai_rating_help_txt += "#### 📊 1. 의견 등급 판정 공식 및 임계치\n"
    ai_rating_help_txt += "종합 산출 점수(`final_score`) 구간에 따라 인공지능이 최종 등급을 규정합니다.\n"
    ai_rating_help_txt += "- 90점 이상 ➔ 강력매수 (Strong Buy)\n"
    ai_rating_help_txt += "- 75점 이상 ➔ 매수 (Buy)\n"
    ai_rating_help_txt += "- 50점 이상 ➔ 매수 대기/중립 (Hold)\n"
    ai_rating_help_txt += "- 35점 이상 ➔ 비중축소 (Reduce)\n"
    ai_rating_help_txt += "- 35점 미만 ➔ 매도/위험회피 (Sell)\n\n"
    
    ai_rating_help_txt += "#### 🧠 2. 현재 수치 기반 실시간 정성 평가\n"
    ai_rating_help_txt += f"현재 종합 평가 점수는 **{final_score:.1f}점**으로 AI 모델 판정 결과 **[{investment_rating['grade']}]** 의견이 발급되었습니다. {investment_rating['desc']}"

    # 6. 최우선 대응 전략 도움말 및 평가
    tactical_help_txt = f"🎯 최우선 대응 전략: **{trade_plan['action']}**\n\n"
    tactical_help_txt += "#### 📊 1. 대응 기법 연산 분기 조건식\n"
    tactical_help_txt += "- `A 등급 (강한 추세)`: `Price > s1 * 0.618` 이고 `MACD Up`인 상태 지속 시 부여\n"
    tactical_help_txt += "- `A 등급 (돌파 매수)`: `Price > r1` 이고 `MACD Up` 이며 `Vol Ratio > 1.1` 인 조건 충족 시 부여\n"
    tactical_help_txt += "- `B 등급 (반등 감시)`: `Price <= s1 * 1.01` 이고 `RSI <= 38` 인 과매도 지지 확인 시 부여\n"
    tactical_help_txt += "- `D 등급 (방어 우선)`: `Price < s1` 이고 `MACD Down` 인 지지 이탈 상태 발생 시 부여\n\n"
    
    tactical_help_txt += "#### 🧠 2. 현재 수치 기반 실시간 정성 평가\n"
    tactical_help_txt += f"현재 주가 `{fmt_price(last_close_val)}{unit}`는 지지선 `{fmt_price(s1_val)}{unit}` 및 저항선 `{fmt_price(r1_val)}{unit}` 범위 내에서 움직이고 있습니다. "
    if last_close_val < s1_val * 1.02:
        tactical_help_txt += "현재 주가가 **지지선 극근접 영역**에 도달했습니다. 반등 신호가 나타나는지 정밀 관찰이 최우선시됩니다."
    elif last_close_val > r1_val * 0.98:
        tactical_help_txt += "현재 주가가 **저항선 극근접 돌파 테스트 영역**에 진입했습니다. 돌파 안착 성공 여부가 트렌드 지속의 분수령이 됩니다."
    else:
        tactical_help_txt += "현재 주가는 지지와 저항 한가운데의 **박스권 중심부**에 위치합니다. 방향 결정 전까지 추격을 삼가고 세부 전술을 고수하십시오."

    # 7. 리스크 & 하락 경보 도움말 및 평가
    risk_help_txt = f"⚠️ 리스크 & 하락 경보: **{'하락 우세' if scenario['bear_prob'] > scenario['bull_prob'] else '상승 우세'}**\n\n"
    risk_help_txt += "#### 📊 1. 몬테카를로 시나리오 확률 연산 공식\n"
    risk_help_txt += "최근 60일 변동성(ATR), 추세 레짐 점수, 수급 다이버전스 유무를 가중 결합하여 향후 10일간 가격 상승/횡보/하락 확률을 10,000회 모의 연산합니다.\n\n"
    risk_help_txt += f"- 상승 시나리오 발생 확률 (`bull_prob`) = **{scenario['bull_prob']:.1f}%**\n"
    risk_help_txt += f"- 하락 시나리오 발생 확률 (`bear_prob`) = **{scenario['bear_prob']:.1f}%**\n"
    risk_help_txt += f"- 횡보 시나리오 발생 확률 (`base_prob`) = **{scenario['base_prob']:.1f}%**\n\n"
    
    risk_help_txt += "#### 🧠 2. 현재 수치 기반 실시간 정성 평가\n"
    if scenario['bull_prob'] > scenario['bear_prob'] + 10:
        risk_help_txt += f"🟢 **[평가: 모멘텀 우수]** 상승 시나리오 확률이 하락 확률 대비 **{scenario['bull_prob'] - scenario['bear_prob']:.1f}%** 높게 형성되어 통계적 상승 탄력이 강합니다. 주가 조정을 매수 기회로 활용 가능합니다."
    elif scenario['bear_prob'] > scenario['bull_prob'] + 10:
        risk_help_txt += f"🔴 **[평가: 하락 편향 심화]** 하락 시나리오 확률이 상승 대비 **{scenario['bear_prob'] - scenario['bull_prob']:.1f}%** 우세하여 추가적인 하락 공격이 우려됩니다. 현금 비중 확대를 최우선으로 검토하십시오."
    else:
        risk_help_txt += "🟡 **[평가: 혼조 박스]** 상승/하락 확률차가 10% 미만인 수렴형 균형 장세입니다. 예측보다는 철저한 돌파/지지 기준의 대응이 요구됩니다."

    # 8. 분석 신뢰도 도움말 및 평가
    reliability_help_txt = f"🔎 분석 신뢰도 판정: **{analysis_reliability['grade']} ({analysis_reliability['score']:.0f}점)**\n\n"
    reliability_help_txt += "#### 📊 1. 데이터 무결성 채점 공식 및 수치 대입\n"
    reliability_help_txt += "공식: `Score` = `Data Count Score(30점)` + `Fundamentals Score(25점)` + `Volume Score(25점)` + `Flow Integrity(20점)`\n\n"
    reliability_help_txt += f"- 분석에 사용된 전체 봉 개수 (`Data Count`) = **{len(df)}개** ➔ **{min(30, int(len(df)/10)):.1f}/30점** 획득\n"
    g_f_available = "유" if global_val_data.get("available") else "무"
    reliability_help_txt += f"- 정밀 재무데이터 수집 여부 (`Fundamentals`) = **{g_f_available}** ➔ **{(25 if g_f_available == '유' else 0):.1f}/25점** 획득\n"
    reliability_help_txt += f"- 최근 거래량 유효성 점수 (`Volume Score`) = **25.0/25점** 획득\n"
    g_flow_integrity = "유" if flow_has_data else "무"
    reliability_help_txt += f"- 투자자별 실시간 순매수 정보 (`Flow Integrity`) = **{g_flow_integrity}** ➔ **{(20 if g_flow_integrity == '유' else 0):.1f}/20점** 획득\n\n"
    
    reliability_help_txt += f"➔ 합산 수치 대입: `Data Count Score + Fundamentals + Volume + Flow` = **{analysis_reliability['score']:.0f} 점**\n\n"
    reliability_help_txt += f"**💡 판정 해설**: 현재 신뢰도 점수는 **{analysis_reliability['score']:.0f}점**으로, 의사결정에 사용하기에 **{'매우 충분한 신뢰 수준' if analysis_reliability['score'] >= 75 else '적정 및 보수적 권장 수준'}**입니다."

    # 9. 추세 구조 도움말
    trend_structure_help_txt = f"📊 추세 구조 판정: **{trend_ctx['structure']}**\n\n"
    trend_structure_help_txt += "**📊 이동평균선 및 VWAP 지수 정배열 연산 공식:**\n"
    trend_structure_help_txt += "- `강력 정배열 (Bullish)`: `MA20 > MA60 > MA120` 조건 충족 시 판정\n"
    trend_structure_help_txt += "- `강력 역배열 (Bearish)`: `MA20 < MA60 < MA120` 조건 충족 시 판정\n"
    trend_structure_help_txt += "- `수렴/혼조세 (Sideways)`: 배열이 서로 교차하거나 평탄할 시 판정\n\n"
    trend_structure_help_txt += f"- 20일 이동평균선 (`MA20`) = **{fmt_price(ind['ma20'].iloc[-1])}{unit}**\n"
    trend_structure_help_txt += f"- 60일 이동평균선 (`MA60`) = **{fmt_price(ind['ma60'].iloc[-1])}{unit}**\n"
    trend_ctx_temp_ma120 = float(ind["ma120"].iloc[-1]) if "ma120" in ind else 0.0
    trend_structure_help_txt += f"- 120일 이동평균선 (`MA120`) = **{fmt_price(trend_ctx_temp_ma120)}{unit}**\n"
    trend_structure_help_txt += f"- 현재 가격 (`price`) = **{fmt_price(last_close_val)}{unit}**\n\n"
    trend_structure_help_txt += f"➔ 대입 조건 검증 결과: **`{trend_ctx['structure']}`** (시장 레짐: `{regime['regime']}`)"

    # 10. 현재가 도움말
    curr_price_help_txt = f"💵 현재가: **{fmt_price(last_close_val)}{unit}**\n\n"
    curr_price_help_txt += "**📊 상세 거래 정보:**\n"
    curr_price_help_txt += f"- 최종 시가 (`Open`) = **{fmt_price(last_open_val)}{unit}**\n"
    curr_price_help_txt += f"- 최종 고가 (`High`) = **{fmt_price(last_high_val)}{unit}**\n"
    curr_price_help_txt += f"- 최종 저가 (`Low`) = **{fmt_price(last_low_val)}{unit}**\n"
    curr_price_help_txt += f"- 전일 대비 등락률 = **{change_pct:+.2f}%**\n\n"
    curr_price_help_txt += f"본 수치는 야후파이낸스를 통해 {time_str} 기준 실시간 반영된 정밀 종가 가격입니다."

    # 11. 수급 도움말
    flow_help_txt_info = f"🏦 최근 5봉 종합 수급 동향: **{flow_bias}**\n\n"
    flow_help_txt_info += "**📊 주체별 누적 거래 자금 규모:**\n"
    flow_help_txt_info += f"- 외국인 5일 누적 순매수: **{abbreviate_num(flow_5_foreign)}{unit}**\n"
    flow_help_txt_info += f"- 기관 5일 누적 순매수: **{abbreviate_num(flow_5_institution)}{unit}**\n"
    flow_help_txt_info += f"- 세력(외인+기관) 합산 자금합계: **{abbreviate_num(_smart5)}{unit}**\n\n"
    flow_help_txt_info += "공식: `flow_bias` = `foreign_net_5d` + `institution_net_5d` ➔ 자금이 양수(+)이면 순유입, 음수(-)이면 순유출로 분류합니다."

    # 12. 피보 위치 도움말
    fibo_zone_help_txt = f"🧬 피보나치 비율상 현재가 위치: **{zone_label}**\n\n"
    fibo_zone_help_txt += "**📊 백분율 구간 도출 연산 공식:**\n"
    fibo_zone_help_txt += "공식: `Position` = `(현재가 - 스윙 저가) / (스윙 고가 - 스윙 저가) × 100%`\n\n"
    fibo_zone_help_txt += f"- 현재 기준가격 (`price`) = **{fmt_price(last_close_val)}{unit}**\n"
    fibo_zone_help_txt += f"- 스윙 최고점 (`high`) = **{fmt_price(main_fib['high'])}{unit}**\n"
    fibo_zone_help_txt += f"- 스윙 최저점 (`low`) = **{fmt_price(main_fib['low'])}{unit}**\n"
    fibo_zone_help_txt += f"- 스윙 총 가격폭 (`range`) = **{fmt_price(main_fib['range'])}{unit}**\n\n"
    fibo_zone_help_txt += f"대입 연산: `({last_close_val} - {main_fib['low']}) / {main_fib['range']} × 100%` = **{current_ratio_100:.1f}%**"

fib_template = select_fibonacci_template(main_fib)
focus_fib = select_focus_fib_level(level_table, last)
pattern_result = analyze_chart_patterns(df, ind, is_kr=is_kr, lookback=pattern_lookback, max_age=pattern_max_age, include_expired=show_expired_patterns)
pattern_result = refine_pattern_result(pattern_result, ind, last)
best_pattern = pattern_result.get("best")
try:
    position_sizing = compute_position_sizing(last, float(ind["atr"].iloc[-1]), float(trade_plan["stop"]))
except Exception:
    _atr_v = float(ind["atr"].iloc[-1])
    position_sizing = {"max_shares": 0, "max_investment": 0.0, "investment_pct": 0.0, "risk_per_share": _atr_v, "kelly_shares": 0, "kelly_pct": 5.0, "atr_stop_medium": last - _atr_v * 2.0, "atr_stop_conservative": last - _atr_v * 1.5, "atr_stop_wide": last - _atr_v * 3.0}
try:
    rsi_divergence = detect_rsi_divergence(ind["close"], ind["rsi"]) or {"type": "none"}
except Exception:
    rsi_divergence = {"type": "none"}
try:
    smc_analysis = detect_smart_money_concepts(df) or {"available": False}
except Exception:
    smc_analysis = {"available": False}
confluence_score = compute_confluence_score(ind, regime, trade_plan, focus_fib, flow_div, best_pattern, factors)
asof_str = df.index[-1].strftime("%Y-%m-%d")
institutional_memo = build_institutional_memo(display_name, regime, trend_ctx, trade_plan, scenario, focus_fib, flow_div)
analysis_exports = build_analysis_exports(display_name, asof_str, investment_rating, regime, trend_ctx, trade_plan, scenario, focus_fib, flow_div, best_pattern, commentary_sections, unit, confluence_score)
today_briefing = build_today_briefing(display_name, regime, trend_ctx, trade_plan, fib_template, focus_fib, flow_bias, flow_has_data)
st.info(f"🗞 오늘의 한줄 브리핑: {today_briefing}")

# ══════════════════════════════════════════════════════════════════════
# REAL-TIME TRADING COCKPIT (초직관적 실시간 매매 의사결정 콕핏)
# ══════════════════════════════════════════════════════════════════════

# Determine action variables
cockpit_status = today_decision['status'] # 'good', 'bad', 'warn'
action_main_val = today_decision['action']
action_desc_val = today_decision['reason']

# ── [고도화 제안] 세력(스마트머니) 연속 수급 및 다이버전스 추적 엔진 ──
f_net_c = ind["foreign_net"]
i_net_c = ind["institution_net"]
close_c = ind["close"]

def get_streak_days(series):
    if len(series) == 0:
        return 0
    streak = 0
    sign = 1 if series.iloc[-1] >= 0 else -1
    for v in series.values[::-1]:
        v_sign = 1 if v >= 0 else -1
        if v_sign == sign:
            streak += 1
        else:
            break
    return streak * sign

f_streak = get_streak_days(f_net_c)
i_streak = get_streak_days(i_net_c)

# Streak text formatting
f_streak_txt = f"<span style='color:#10b981; font-weight:bold;'>{f_streak}일 연속 순매수</span>" if f_streak > 0 else f"<span style='color:#ef4444; font-weight:bold;'>{abs(f_streak)}일 연속 순매도</span>" if f_streak < 0 else "순매매 없음"
i_streak_txt = f"<span style='color:#10b981; font-weight:bold;'>{i_streak}일 연속 순매수</span>" if i_streak > 0 else f"<span style='color:#ef4444; font-weight:bold;'>{abs(i_streak)}일 연속 순매도</span>" if i_streak < 0 else "순매매 없음"

# Smart money cumulative flow divergence (last 10 days)
smart_cum_c = (f_net_c + i_net_c).cumsum()
price_diff_10d = close_c.iloc[-1] - close_c.iloc[-10] if len(close_c) >= 10 else 0
smart_diff_10d = smart_cum_c.iloc[-1] - smart_cum_c.iloc[-10] if len(smart_cum_c) >= 10 else 0

divergence_status_html = "<span style='color:#94a3b8;'>특이 다이버전스 없음 (중립)</span>"
if price_diff_10d < 0 and smart_diff_10d > 0:
    divergence_status_html = "<span style='color:#10b981; font-weight:bold; text-shadow:0 0 8px rgba(16,185,129,0.3);'>🔥 상승 다이버전스 포착! (주가 하락하나 세력 강력매집)</span>"
elif price_diff_10d > 0 and smart_diff_10d < 0:
    divergence_status_html = "<span style='color:#ef4444; font-weight:bold; text-shadow:0 0 8px rgba(239,68,68,0.3);'>🚨 하락 다이버전스 발견! (주가 상승하나 세력 몰래탈출)</span>" 

# Determine color palette
if cockpit_status == 'good':
    border_col_html = "#10b981" # Green
    accent_col_html = "#34d399"
    action_bg_html = "#064e3b"
    action_text_col_html = "#34d399"
    action_col_html = "#10b981"
    action_badge_html = "추천 행동: 진입/보유"
elif cockpit_status == 'bad':
    border_col_html = "#ef4444" # Red
    accent_col_html = "#f87171"
    action_bg_html = "#7f1d1d"
    action_text_col_html = "#f87171"
    action_col_html = "#ef4444"
    action_badge_html = "추천 행동: 위험 방어"
else:
    border_col_html = "#f59e0b" # Orange
    accent_col_html = "#fbbf24"
    action_bg_html = "#78350f"
    action_text_col_html = "#fbbf24"
    action_col_html = "#f59e0b"
    action_badge_html = "추천 행동: 관망 대기"

# Risk/Reward calculations
stop_price_val = trade_plan['stop']
target_price_val = trade_plan['target1']
rr_ratio_val = trade_plan['rr1']

# Capital Allocation suggestion
if action_main_val == "금일 추매/매수 검토" or "강력매수" in investment_rating['grade']:
    alloc_pct_html = "자산 대비 <strong>20% ~ 30%</strong> 적극 매수"
elif "매수" in action_main_val:
    alloc_pct_html = "자산 대비 <strong>10% ~ 20%</strong> 분할 진입"
elif "관망" in action_main_val:
    alloc_pct_html = "기존 비중 유지 (<strong>신규 진입 보류</strong>)"
else:
    alloc_pct_html = "비중 축소 (<strong>0% ~ 5%</strong> 최소 비중)"

# Risk/Reward indicator text
if rr_ratio_val >= 2.0:
    rr_text_html = f"{rr_ratio_val:.2f} : 1 <span style='color:#10b981; font-size:12px; font-weight:normal;'> (매우 우수)</span>"
    rr_color_html = "#10b981"
elif rr_ratio_val >= 1.2:
    rr_text_html = f"{rr_ratio_val:.2f} : 1 <span style='color:#34d399; font-size:12px; font-weight:normal;'> (양호)</span>"
    rr_color_html = "#34d399"
else:
    rr_text_html = f"{rr_ratio_val:.2f} : 1 <span style='color:#ef4444; font-size:12px; font-weight:normal;'> (불리 - 진입 비추천)</span>"
    rr_color_html = "#ef4444"

# Current price location on bar
price_pos_pct_html = int(np.clip(((last - stop_price_val) / (target_price_val - stop_price_val + 1e-9)) * 100, 2, 98))

# Dynamic Checklist items based on signal
if cockpit_status == 'good':
    checklist_items_html = f"""
    <li style="margin-bottom:4px;">1️⃣ 현재가 <strong>{fmt_price(last)}{unit}</strong> 이하 분할 매수 1차 주문 실행</li>
    <li style="margin-bottom:4px;">2️⃣ 1차 지지선 <strong>{fmt_price(trade_plan['support1'])}{unit}</strong> 부근 지지 시 추가 매수</li>
    <li style="margin-bottom:4px;">3️⃣ 절대 방어선 <strong>{fmt_price(stop_price_val)}{unit}</strong> 종가 기준 이탈 시 전량 손절 감수</li>
    <li style="margin-bottom:4px;">4️⃣ 1차 목표가 <strong>{fmt_price(target_price_val)}{unit}</strong> 도달 시 50% 분할 익절</li>
    """
elif cockpit_status == 'bad':
    checklist_items_html = f"""
    <li style="margin-bottom:4px;">1️⃣ 신규 매수 <strong>절대 금지</strong> 및 기존 물량 손실 최소화 준비</li>
    <li style="margin-bottom:4px;">2️⃣ 현재 종가 기준으로 지지선 <strong>{fmt_price(trade_plan['support1'])}{unit}</strong> 붕괴 확인 시 비중 50% 축소</li>
    <li style="margin-bottom:4px;">3️⃣ 최종 데드라인 <strong>{fmt_price(stop_price_val)}{unit}</strong> 터치 즉시 전량 매도</li>
    <li style="margin-bottom:4px;">4️⃣ 반등 시 <strong>{fmt_price(trade_plan['resist1'])}{unit}</strong> 부근에서 전량 현금화</li>
    """
else:
    checklist_items_html = f"""
    <li style="margin-bottom:4px;">1️⃣ 상/하단 방향성이 명확해질 때까지 <strong>신규 자금 집행 보류</strong></li>
    <li style="margin-bottom:4px;">2️⃣ 위로 핵심 돌파가격 <strong>{fmt_price(trade_plan['breakout_entry'])}{unit}</strong> 종가 안착 여부 관찰</li>
    <li style="margin-bottom:4px;">3️⃣ 아래로 핵심 지지가격 <strong>{fmt_price(trade_plan['support1'])}{unit}</strong> 재지지 확인</li>
    <li style="margin-bottom:4px;">4️⃣ 기존 보유자는 절대 방어선 <strong>{fmt_price(stop_price_val)}{unit}</strong> 기준선 홀딩</li>
    """

# ── [고도화] 전일대비 변동 수치 및 기호 계산 ──
# 한국 주식 컨벤션: 상승=빨간색(#ff4d6d), 하락=파란색(#4d9fff) / 미국은 반대
diff_val = last - prev
if diff_val > 0:
    sign_char = "▲"
    sign_color = "#ff4d6d" if is_kr else "#00d4a8"  # KRX: 상승=빨간색, US: 상승=초록색
    pct_sign = "+"
elif diff_val < 0:
    sign_char = "▼"
    sign_color = "#4d9fff" if is_kr else "#ff4d6d"  # KRX: 하락=파란색, US: 하락=빨간색
    pct_sign = ""
else:
    sign_char = ""
    sign_color = "#94a3b8"
    pct_sign = ""

if not is_kr:
    diff_txt = f"{sign_char}{abs(diff_val):,.2f}$" if diff_val != 0 else "0"
else:
    diff_txt = f"{sign_char}{fmt_price(abs(diff_val))}원" if diff_val != 0 else "0"

change_span_html = f"<span style='color:{sign_color}; font-size:12.5px; font-weight:800; margin-left:6px;'>{diff_txt} ({pct_sign}{change_pct:.2f}%)</span>"

# ── [HTS 고도화] 시가/고가/저가 수치 및 마켓정보 연동 ──
last_open_val = float(df["Open"].iloc[-1])
last_high_val = float(df["High"].iloc[-1])
last_low_val = float(df["Low"].iloc[-1])

open_txt = fmt_price(last_open_val)
high_txt = fmt_price(last_high_val)
low_txt = fmt_price(last_low_val)

# ── [대체거래소 NXT 정밀 이식] 국내 대체거래소(NXT) 세션 감시 및 마켓 프리픽스 연동 ──
from datetime import datetime as dt_now
now_hour = dt_now.now().hour
now_minute = dt_now.now().minute
now_time_val = now_hour * 100 + now_minute

if is_kr:
    if "NXT" in market_type:
        market_prefix = "NXT"
        # 넥스트레이드 프리마켓(08:00~08:50) / 정규장(09:00:30~15:20) / 애프터마켓(15:30~20:00) 연동
        if 800 <= now_time_val < 850:
            status_label = "현재가 (프리마켓)"
        elif 900 <= now_time_val <= 1520:
            status_label = "현재가 (정규장)"
        elif 1530 <= now_time_val < 2000:
            status_label = "현재가 (애프터마켓)"
        else:
            status_label = "종가"
    else:
        market_prefix = "KRX"
        # 한국거래소 정규장(09:00~15:30) 연동
        if 900 <= now_time_val <= 1530:
            status_label = "현재가"
        else:
            status_label = "종가"
else:
    # 해외(미국) 주식의 경우 원래 거래소(NASDAQ/NYSE) 정보를 표기
    try:
        market_prefix = meta.get("exchange", "NASDAQ")
        if market_prefix in ["NYQ", "NYSE", "NYSE MKT"]:
            market_prefix = "NYSE"
        elif market_prefix in ["NMS", "NAS", "NASDAQ"]:
            market_prefix = "NASDAQ"
        else:
            market_prefix = "NASDAQ"
    except Exception:
        market_prefix = "NASDAQ"
    status_label = "현재가" if timeframe in ["5m", "15m", "30m", "1h"] else "종가"

# Render Cockpit Markup
cockpit_html = f"""
<div style="background-color: #0b111e; border: 2px solid {border_col_html}; border-radius: 12px; padding: 20px; margin-bottom: 25px; box-shadow: 0 4px 15px rgba(0,0,0,0.5);">
    <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #1f2d47; padding-bottom: 12px; margin-bottom: 15px;">
        <span style="font-size: 18px; font-weight: bold; color: {accent_col_html}; font-family: sans-serif;">🦅 실시간 트레이딩 의사결정 콕핏 (Real-Time Trading Cockpit)</span>
        <span style="background-color: {action_bg_html}; color: {action_text_col_html}; font-weight: bold; padding: 4px 12px; border-radius: 20px; font-size: 12px; text-transform: uppercase;">{action_badge_html}</span>
    </div>
    
    <div style="display: grid; grid-template-columns: 1.1fr 0.9fr; gap: 20px;">
        <!-- Left panel: Decision & Checklist -->
        <div style="background-color: #121b2d; border-radius: 8px; padding: 15px; border-left: 5px solid {border_col_html};">
            <span style="font-size: 11px; font-weight: bold; color: #94a3b8; text-transform: uppercase;">🧭 당장 행동 강령 (Immediate Action Directive)</span>
            <div style="font-size: 32px; font-weight: 900; font-weight: bold; color: {action_col_html}; margin: 8px 0;">{action_main_val}</div>
            <p style="color: #cbd5e1; font-size: 12.5px; line-height: 1.5; margin-bottom: 12px; margin-top: 4px;">{action_desc_val}</p>
            
            <div style="border-top: 1px dashed #1f2d47; padding-top: 10px;">
                <span style="font-size: 11px; font-weight: bold; color: #94a3b8; display: block; margin-bottom: 6px;">📋 실시간 거래 오더 가이드 (Order Placement Guide):</span>
                <ul style="margin: 0; padding-left: 18px; color: #e2e8f0; font-size: 14px; line-height: 1.7; font-weight: 700;">
                    {checklist_items_html}
                </ul>
            </div>
        </div>
        
        <!-- Right panel: Allocation & Risk/Reward Gauge -->
        <div style="background-color: #121b2d; border-radius: 8px; padding: 15px; display: flex; flex-direction: column; justify-content: space-between;">
            <div>
                <span style="font-size: 11px; font-weight: bold; color: #94a3b8; text-transform: uppercase; display: block; margin-bottom: 10px;">📊 포지션 모델링 & 자금 배정</span>
                
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; border-bottom: 1px solid #1a2436; padding-bottom: 6px;">
                    <span style="color: #94a3b8; font-size: 12px;">권장 투자 비중</span>
                    <span style="font-size: 17px; font-weight: 850; color: #38bdf8;">{alloc_pct_html}</span>
                </div>
                
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; border-bottom: 1px solid #1a2436; padding-bottom: 6px;">
                    <span style="color: #94a3b8; font-size: 12px;">1차 목표가 손익비</span>
                    <span style="font-size: 13.5px; font-weight: bold; color: {rr_color_html};">{rr_text_html}</span>
                </div>
                
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; border-bottom: 1px solid #1a2436; padding-bottom: 6px;">
                    <span style="color: #94a3b8; font-size: 12px;">외인 / 기관 연속 수급</span>
                    <span style="font-size: 12px;">외인: {f_streak_txt} / 기관: {i_streak_txt}</span>
                </div>
                
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; border-bottom: 1px solid #1a2436; padding-bottom: 6px;">
                    <span style="color: #94a3b8; font-size: 12px;">수급 다이버전스</span>
                    <span style="font-size: 12px;">{divergence_status_html}</span>
                </div>
            </div>
            
            <!-- Price position visual bar -->
            <div style="margin-top: 5px;">
                <span style="color: #94a3b8; font-size: 11px; display: block; margin-bottom: 8px; font-weight: bold;">📍 주요 Target 및 현재가 위치:</span>
                <div style="height: 8px; width: 100%; background-color: #1e293b; border-radius: 4px; position: relative; margin-bottom: 6px;">
                    <!-- Stop loss bar -->
                    <div style="position: absolute; left: 0%; height: 100%; width: 3%; background-color: #ef4444; border-top-left-radius: 4px; border-bottom-left-radius: 4px;"></div>
                    <!-- Target bar -->
                    <div style="position: absolute; right: 0%; height: 100%; width: 3%; background-color: #10b981; border-top-right-radius: 4px; border-bottom-right-radius: 4px;"></div>
                    <!-- Current price pin -->
                    <div style="position: absolute; left: {price_pos_pct_html}%; top: -4px; height: 16px; width: 4px; background-color: #38bdf8; border-radius: 2px; box-shadow: 0 0 6px #38bdf8;"></div>
                </div>
                <div style="display: flex; justify-content: space-between; font-size: 12.5px; color: #94a3b8; font-weight: 700; line-height: 1.4;">
                    <span>🚨 절대방어(손절)<br><strong style="color:#ef4444; font-size: 13.5px;">{fmt_price(stop_price_val)}{unit}</strong></span>
                    <span style="color: #38bdf8; font-weight: 900; font-size:14.5px; text-align: center; text-shadow: 0 0 6px rgba(56,189,248,0.2);">{market_prefix} {status_label} {fmt_price(last)}{unit}{change_span_html}<br><span style="color: #94a3b8; font-size: 11.5px; font-weight:700; display:block; margin: 4px 0;">시가 {open_txt}{unit} | 고가 {high_txt}{unit} | 저가 {low_txt}{unit}</span><span style="font-size: 10.5px; font-weight: 600; color: #94a3b8; display: block; margin-top: 4px;">{time_str} 기준</span></span>
                    <span style="text-align: right;">🎯 1차목표<br><strong style="color:#10b981; font-size: 13.5px;">{fmt_price(target_price_val)}{unit}</strong></span>
                </div>
            </div>
        </div>
    </div>
</div>
"""
st.markdown("\n".join([line.strip() for line in cockpit_html.split("\n")]), unsafe_allow_html=True)


# ── KPI cards ──
# ── [HTS 고도화] 모든 요약 카드에 산출 수식 및 실제 수치 대입 전수 추가 ──

# 1. 금일 현재 대응 도움말
decision_help_txt = f"🧭 금일 현재 대응 판정: **{today_decision['action']}**\n\n"
decision_help_txt += "**📊 종합 기술분석 점수 산출 공식:**\n"
decision_help_txt += "공식: `Score` = `Factor Score × 0.55` + `Fib Score × 0.22` + `Trend Score × 4.5` + `Signal Bonus` + `Fund Adj` - `Reliability Penalty`\n\n"
decision_help_txt += f"- 멀티팩터 모멘텀 점수 (`Factor Score`) = **{factors['total']:.1f} 점** (가중치 55%)\n"
decision_help_txt += f"- 피보나치 비율 위치 점수 (`Fib Score`) = **{fib_score:.1f} 점** (가중치 22%)\n"
decision_help_txt += f"- 시장 추세 강도 점수 (`Trend Score`) = **{regime['trend_score']:.1f} 점** (가중치 4.5배)\n"
decision_help_txt += f"- 매매 신호 등급 보너스 (`Signal Bonus`) = **{8 if trade_plan['signal_grade'] == 'A' else 4 if trade_plan['signal_grade'] == 'B' else 0:.1f} 점**\n"
decision_help_txt += f"- 펀더멘털 위험도 보정치 (`Fund Adj`) = **{fund_risk_adj['adj']:.1f} 점**\n"
decision_help_txt += f"- 데이터 분석 신뢰도 감점 (`Reliability Penalty`) = **-{reliability_penalty:.1f} 점**\n\n"
decision_help_txt += f"**대입 계산:** `{factors['total']:.1f} × 0.55` + `{fib_score:.1f} × 0.22` + `{regime['trend_score']:.1f} × 4.5` + `{(8 if trade_plan['signal_grade'] == 'A' else 4 if trade_plan['signal_grade'] == 'B' else 0)}` + `{fund_risk_adj['adj']}` - `{reliability_penalty:.1f}` = **{final_score:.1f} 점** (최종 점수)\n"
decision_help_txt += f"- 최종 판정 등급: **{today_decision['grade']}**\n"
decision_help_txt += f"- 판정 핵심 근거: {today_decision['reason']}"

# 2. AI 종합 투자 의견 도움말
ai_rating_help_txt = f"💡 AI 종합 투자 의견: **{investment_rating['grade']}**\n\n"
ai_rating_help_txt += "**📊 의견 등급 판정 공식 및 임계치:**\n"
ai_rating_help_txt += "종합 산출 점수(`final_score`) 구간에 따라 인공지능이 최종 등급을 결정합니다.\n"
ai_rating_help_txt += "- 90점 이상 ➔ 강력매수 (Strong Buy)\n"
ai_rating_help_txt += "- 75점 이상 ➔ 매수 (Buy)\n"
ai_rating_help_txt += "- 50점 이상 ➔ 매수 대기/중립 (Hold)\n"
ai_rating_help_txt += "- 35점 이상 ➔ 비중축소 (Reduce)\n"
ai_rating_help_txt += "- 35점 미만 ➔ 매도/위험회피 (Sell)\n\n"
ai_rating_help_txt += f"- 현재 종합 점수 대입: **{final_score:.1f} 점** ➔ 등급 판정 결과: **{investment_rating['grade']}**"

# 3. 최우선 대응 전략 도움말
tactical_help_txt = f"🎯 최우선 대응 전략: **{trade_plan['action']}**\n\n"
tactical_help_txt += "**📊 대응 기법 연산 분기 조건식:**\n"
tactical_help_txt += "- `A 등급 (강한 추세)`: `Price > s1 * 0.618` 이고 `MACD Up`인 상태 지속 시 부여\n"
tactical_help_txt += "- `A 등급 (돌파 매수)`: `Price > r1` 이고 `MACD Up` 이며 `Vol Ratio > 1.1` 인 조건 충족 시 부여\n"
tactical_help_txt += "- `B 등급 (반등 감시)`: `Price <= s1 * 1.01` 이고 `RSI <= 38` 인 과매도 지지 확인 시 부여\n"
tactical_help_txt += "- `D 등급 (방어 우선)`: `Price < s1` 이고 `MACD Down` 인 지지 이탈 상태 발생 시 부여\n\n"
tactical_help_txt += f"- 현재 주가 = **{fmt_price(last_close_val)}{unit}**\n"
tactical_help_txt += f"- 1차 지지 가격 (`s1`) = **{fmt_price(s1_val)}{unit}**\n"
tactical_help_txt += f"- 1차 저항 가격 (`r1`) = **{fmt_price(r1_val)}{unit}**\n"
tactical_help_txt += f"- 현재 MACD 상태 = **{'MACD 상향돌파(Golden Cross)' if float(ind['macd'].iloc[-1]) > float(ind['signal'].iloc[-1]) else 'MACD 하향이탈(Dead Cross)'}**\n"
tactical_help_txt += f"- 현재 RSI 지표 = **{float(ind['rsi'].iloc[-1]):.1f}**\n\n"
tactical_help_txt += f"➔ 연산 판정 결과: **{trade_plan['action']}**\n"
tactical_help_txt += f"- 세부 전술: {trade_plan['tactical']}"

# 4. 리스크 & 하락 경보 도움말
risk_help_txt = f"⚠️ 리스크 & 하락 경보: **{'하락 우세' if scenario['bear_prob'] > scenario['bull_prob'] else '상승 우세'}**\n\n"
risk_help_txt += "**📊 몬테카를로 시나리오 확률 연산 공식:**\n"
risk_help_txt += "최근 60일 변동성(ATR), 추세 레짐 점수, 수급 다이버전스 유무를 가중 결합하여 향후 10일간 가격 상승/횡보/하락 확률을 10,000회 모의 연산합니다.\n\n"
risk_help_txt += f"- 상승 시나리오 발생 확률 (`bull_prob`) = **{scenario['bull_prob']:.1f}%**\n"
risk_help_txt += f"- 하락 시나리오 발생 확률 (`bear_prob`) = **{scenario['bear_prob']:.1f}%**\n"
risk_help_txt += f"- 횡보 시나리오 발생 확률 (`base_prob`) = **{scenario['base_prob']:.1f}%**\n\n"
risk_help_txt += f"➔ 양방향 가중 스프레드: `abs({scenario['bull_prob']:.1f} - {scenario['bear_prob']:.1f})` = **{abs(scenario['bull_prob'] - scenario['bear_prob']):.1f}%** 편차 발생"

# 5. 분석 신뢰도 도움말
reliability_help_txt = f"🔎 분석 신뢰도 판정: **{analysis_reliability['grade']} ({analysis_reliability['score']:.0f}점)**\n\n"
reliability_help_txt += "**📊 데이터 무결성 채점 공식 및 수치 대입:**\n"
reliability_help_txt += "공식: `Score` = `Data Count Score(30점)` + `Fundamentals Score(25점)` + `Volume Score(25점)` + `Flow Integrity(20점)`\n\n"
reliability_help_txt += f"- 분석에 사용된 전체 봉 개수 (`Data Count`) = **{len(df)}개** ➔ **{min(30, int(len(df)/10)):.1f}/30점** 획득\n"
g_f_available = "유" if global_val_data.get("available") else "무"
reliability_help_txt += f"- 정밀 재무데이터 수집 여부 (`Fundamentals`) = **{g_f_available}** ➔ **{(25 if g_f_available == '유' else 0):.1f}/25점** 획득\n"
reliability_help_txt += f"- 최근 거래량 유효성 점수 (`Volume Score`) = **25.0/25점** 획득\n"
g_flow_integrity = "유" if flow_has_data else "무"
reliability_help_txt += f"- 투자자별 실시간 순매수 정보 (`Flow Integrity`) = **{g_flow_integrity}** ➔ **{(20 if g_flow_integrity == '유' else 0):.1f}/20점** 획득\n\n"
reliability_help_txt += f"➔ 합산 수치 대입: `Data Count Score + Fundamentals + Volume + Flow` = **{analysis_reliability['score']:.0f} 점**"

# 6. 추세 구조 도움말
trend_structure_help_txt = f"📊 추세 구조 판정: **{trend_ctx['structure']}**\n\n"
trend_structure_help_txt += "**📊 이동평균선 및 VWAP 지수 정배열 연산 공식:**\n"
trend_structure_help_txt += "- `강력 정배열 (Bullish)`: `MA20 > MA60 > MA120` 조건 충족 시 판정\n"
trend_structure_help_txt += "- `강력 역배열 (Bearish)`: `MA20 < MA60 < MA120` 조건 충족 시 판정\n"
trend_structure_help_txt += "- `수렴/혼조세 (Sideways)`: 배열이 서로 교차하거나 평탄할 시 판정\n\n"
trend_structure_help_txt += f"- 20일 이동평균선 (`MA20`) = **{fmt_price(ind['ma20'].iloc[-1])}{unit}**\n"
trend_structure_help_txt += f"- 60일 이동평균선 (`MA60`) = **{fmt_price(ind['ma60'].iloc[-1])}{unit}**\n"
trend_ctx_temp_ma120 = float(ind["ma120"].iloc[-1]) if "ma120" in ind else 0.0
trend_structure_help_txt += f"- 120일 이동평균선 (`MA120`) = **{fmt_price(trend_ctx_temp_ma120)}{unit}**\n"
trend_structure_help_txt += f"- 현재 가격 (`price`) = **{fmt_price(last_close_val)}{unit}**\n"

# 7. 현재가 도움말
curr_price_help_txt = f"💵 현재가: **{fmt_price(last_close_val)}{unit}**\n\n"
curr_price_help_txt += "**📊 상세 거래 정보:**\n"
curr_price_help_txt += f"- 최종 시가 (`Open`) = **{fmt_price(last_open_val)}{unit}**\n"
curr_price_help_txt += f"- 최종 고가 (`High`) = **{fmt_price(last_high_val)}{unit}**\n"
curr_price_help_txt += f"- 최종 저가 (`Low`) = **{fmt_price(last_low_val)}{unit}**\n"
curr_price_help_txt += f"- 전일 대비 등락률 = **{change_pct:+.2f}%**\n\n"
curr_price_help_txt += f"본 수치는 야후파이낸스를 통해 {time_str} 기준 실시간 반영된 정밀 종가 가격입니다."

# 8. 수급 도움말
flow_help_txt_info = f"🏦 최근 5봉 종합 수급 동향: **{flow_bias}**\n\n"
flow_help_txt_info += "**📊 주체별 누적 거래 자금 규모:**\n"
flow_help_txt_info += f"- 외국인 5일 누적 순매수: **{abbreviate_num(flow_5_foreign)}{unit}**\n"
flow_help_txt_info += f"- 기관 5일 누적 순매수: **{abbreviate_num(flow_5_institution)}{unit}**\n"
flow_help_txt_info += f"- 세력(외인+기관) 합산 자금합계: **{abbreviate_num(_smart5)}{unit}**\n\n"
flow_help_txt_info += "공식: `flow_bias` = `foreign_net_5d` + `institution_net_5d` ➔ 자금이 양수(+)이면 순유입, 음수(-)이면 순유출로 분류합니다."

# 9. 피보 위치 도움말
fibo_zone_help_txt = f"🧬 피보나치 비율상 현재가 위치: **{zone_label}**\n\n"
fibo_zone_help_txt += "**📊 백분율 구간 도출 연산 공식:**\n"
fibo_zone_help_txt += "공식: `Position` = `(현재가 - 스윙 저가) / (스윙 고가 - 스윙 저가) × 100%`\n\n"
fibo_zone_help_txt += f"- 현재 기준가격 (`price`) = **{fmt_price(last_close_val)}{unit}**\n"
fibo_zone_help_txt += f"- 스윙 최고점 (`high`) = **{fmt_price(main_fib['high'])}{unit}**\n"
fibo_zone_help_txt += f"- 스윙 최저점 (`low`) = **{fmt_price(main_fib['low'])}{unit}**\n"
fibo_zone_help_txt += f"- 스윙 총 가격폭 (`range`) = **{fmt_price(main_fib['range'])}{unit}**\n\n"
fibo_zone_help_txt += f"대입 연산: `({last_close_val} - {main_fib['low']}) / {main_fib['range']} × 100%` = **{current_ratio_100:.1f}%**"

top_kpi_cards = [
    {"title": "🧭 금일 현재 대응", "value": today_decision['action'], "sub": f"{today_decision['grade']} · {today_decision['reason'][:70]}", "help": decision_help_txt, "mode": "text"},
    {"title": "💡 AI 종합 투자 의견", "value": investment_rating['grade'] + " (" + investment_rating['eng'] + ")", "sub": investment_rating['desc'], "help": ai_rating_help_txt, "mode": "text"},
    {"title": "🎯 최우선 대응 전략", "value": trade_plan['action'], "sub": trade_plan['tactical'][:60], "help": tactical_help_txt, "mode": "text"},
    {"title": "⚠️ 리스크 & 하락 경보", "value": "상승" if scenario['bull_prob'] > scenario['bear_prob'] else "하락 우세", "sub": f"상승 {scenario['bull_prob']:.0f}% / 하락 {scenario['bear_prob']:.0f}%", "help": risk_help_txt, "mode": "text"},
    {"title": "🚀 단기 목표가", "value": f"{fmt_price(trade_plan['target1'])}{unit}", "sub": f"기대수익률: +{max(0, ((trade_plan['target1']/last)-1)*100):.1f}%", "help": target1_help_txt, "mode": "text"},
    {"title": "🛡️ 절대 방어선", "value": f"{fmt_price(trade_plan['stop'])}{unit}", "sub": f"손절가", "help": stop_help_txt, "mode": "text"},

    {"title": "🔎 분석 신뢰도", "value": f"{analysis_reliability['grade']} ({analysis_reliability['score']:.0f}점)", "sub": (analysis_reliability['warnings'][0] if analysis_reliability['warnings'] else "데이터 품질 양호"), "help": reliability_help_txt, "mode": "text"},
]
if elite_priority_mode:
    top_kpi_cards.insert(1, {"title": "🎓 엘리트 우선모드", "value": f"{elite_model['grade']} ({elite_model['score']:.0f}점)", "sub": elite_model['action'], "help": "엘리트강사식 추세·거래량·눌림/돌파·지지/손절 우선 모델입니다.", "mode": "text"})
# ── 주요 종목 요약 (추세 구조, 현재가, 수급, 피보 위치) 최상단 상시표시 ──
    # 타임스탬프(time_str)는 상단에서 글로벌 정의되어 상속됩니다.

    main_summary_cards = [
        {"icon": "📊", "title": "추세 구조", "value": trend_ctx["structure"], "sub": f"레짐 {regime['regime']}", "help": trend_structure_help_txt, "mode": "text"},
        {"icon": "💵", "title": "현재가", "value": f"{fmt_price(last)}{unit}", "sub": f"전일대비 {change_pct:+.2f}% {time_str} 기준", "help": curr_price_help_txt, "mode": "text"},
        {"icon": "🏦", "title": "수급", "value": flow_bias, "sub": f"최근5봉 외인 {abbreviate_num(flow_5_foreign)} / 기관 {abbreviate_num(flow_5_institution)}", "help": flow_help_txt_info, "mode": "text"},
        {"icon": "🧬", "title": "피보 위치", "value": zone_label, "sub": f"스윙 내 {current_ratio_100:.1f}%", "help": fibo_zone_help_txt, "mode": "text"},
    ]
    if np.isfinite(global_fair_val):
        main_summary_cards.append({
            "icon": "💎", "title": "복합 적정주가", "value": f"{fmt_price(global_fair_val)}{unit}",
            "sub": f"상승여력: {((global_fair_val/last)-1)*100:+.1f}%", "help": fair_help_txt, "mode": "text"
        })
    st.markdown("<h3 style='margin-bottom:0.4rem;'>🧭 주요 종목 요약 (Market Summary Header)</h3>", unsafe_allow_html=True)
    render_kpi_cards(main_summary_cards, cols_per_row=(2 if compact_mode else 5))

    st.markdown("<h3 style='margin-bottom:0.4rem; margin-top:0.8rem;'>📡 종합 기술 분석 지표 (Comprehensive Market KPIs)</h3>", unsafe_allow_html=True)
    render_kpi_cards(top_kpi_cards, cols_per_row=(2 if compact_mode else 4))

with st.expander("📘 각 메뉴 역할/활용 TIP 보기", expanded=False):
    st.caption("탭이 많아진 만큼 각 메뉴의 목적과 활용 순서를 정리했습니다. 메뉴 선택 전 이 표를 열어 역할을 확인하세요.")
    menu_guide_rows = [
        {"메뉴": "📈 메인 차트", "역할": "오늘 추매·매도·관망 결론과 핵심 차트", "활용 TIP": "금일 현재 대응 카드와 긴급 매수/매도 사인을 먼저 확인"},
        {"메뉴": "🧬 피보나치 마스터", "역할": "핵심 지지/저항·확장 목표", "활용 TIP": "0.382/0.5/0.618 및 손절선 확인"},
        {"메뉴": "🌊 엘리어트 파동", "역할": "큰 파동과 조정 사이클", "활용 TIP": "충동파/조정파 여부와 트랩 구간 확인"},
        {"메뉴": "🏢 기업분석", "역할": "펀더멘털·기업가치·경쟁사 비교", "활용 TIP": "현재/미래 적정가와 국내/해외 Peer 배수 확인"},
        {"메뉴": "🧠 AI 리포트", "역할": "기관 리포트식 종합 요약", "활용 TIP": "투자포인트와 리스크 요인 저장/출력"},
        {"메뉴": "📡 멀티팩터", "역할": "모멘텀·거래량·재무·밸류 점수", "활용 TIP": "어떤 요소가 강점/약점인지 확인"},
        {"메뉴": "🛡 리스크·시그널", "역할": "손절·목표·포지션 사이징", "활용 TIP": "매수 전 1% 리스크 수량과 손절가 확인"},
        {"메뉴": "🔮 시나리오", "역할": "상승/횡보/하락 확률", "활용 TIP": "하락확률이 높으면 신규매수 금지"},
        {"메뉴": "🎯 오늘의 매매 플랜", "역할": "당일 체크리스트", "활용 TIP": "눌림가·돌파가·손절가·목표가 확인"},
        {"메뉴": "📊 CCI 단기매매", "역할": "CCI+DMI+BI 단기 전략", "활용 TIP": "CCI 100 돌파, -DI 10 이하, BI 우상향 동시 확인"},
        {"메뉴": "💎 밸류에이션+", "역할": "복합 적정주가 모델", "활용 TIP": "DCF/Peer PER/PBR/EV·EBITDA 산출근거 확인"},
        {"메뉴": "📅 증시캘린더", "역할": "실적·경제지표·휴장 일정", "활용 TIP": "실적 전후 변동성 대비"},
    ]
    st.dataframe(pd.DataFrame(menu_guide_rows), width='stretch', hide_index=True)

tabs = st.tabs(["📈 메인 차트", "🧬 피보나치 마스터", "🌊 엘리어트 파동", "🏢 기업분석", "🧠 AI 리포트", "📡 멀티팩터", "🛡 리스크·시그널", "🔮 시나리오", "⏰ 알림", "💼 포트폴리오", "🎯 오늘의 매매 플랜", "🧪 백테스트", "🔎 스캐너", "🧩 패턴분석", "🧪 테스트 모드", "📘 도움말", "💎 밸류에이션+", "📅 증시캘린더", "📊 CCI 단기매매", "🔥 분봉 거래대금 단타"])

# ══════════════════════════════════════════════════════════════════════
# TAB 1: MAIN CHART
# ══════════════════════════════════════════════════════════════════════
with tabs[0]:
    # 주요 종목 요약 카드가 최상단 상시표시 영역으로 이동되었습니다.
    if elite_priority_mode:
        with st.expander("🎓 엘리트강사 이론 우선 적용 로직 / 현재 판정", expanded=True):
            ec1, ec2, ec3 = st.columns(3)
            ec1.metric("엘리트 점수", f"{elite_model['score']:.0f}점")
            ec2.metric("판정", elite_model['grade'])
            ec3.metric("액션", elite_model['action'])
            if elite_model.get('buy_points'):
                render_info_lines("매수 근거", elite_model['buy_points'], icon="🟢")
            if elite_model.get('sell_points'):
                render_info_lines("방어/매도 근거", elite_model['sell_points'], icon="🔴")
            if elite_model.get('neutral_points'):
                render_info_lines("확인 필요", elite_model['neutral_points'], icon="🟡")
            st.markdown("**현재 차트의 엘리트 기법별 판정 결과**")
            elite_breakdown_df = pd.DataFrame(elite_breakdown_rows)
            if not elite_breakdown_df.empty:
                with st.popover("❓ 엘리트 기법별 판정공식 및 규칙 해설"):
                    st.markdown("""
                    #### 🎓 엘리트 마스터 기술분석 기법 규칙 해설
                    1. **일목균형표 (Ichimoku Clouds)**:
                       - **매수 우세**: 주가가 선행구름 위에 안착하고, 전환선 > 기준선이며, 후행스팬이 26일 전 주가 위에 위치할 시 강력 상승세로 판정합니다.
                    2. **DMI / ADX 추세강도**:
                       - **매수 압축**: $-DI < 10$ 이고 $+DI > 30$ 이며, $ADX$의 기울기가 증가할 때 강력 매수 소화 상태로 판정합니다.
                    3. **CCI + BI 단기 수급**:
                       - **3중 결합 매수**: $CCI > 100$ (과열 돌파) 및 큰손 수급선 $BI$가 우상향할 때 단기 급등 시그널로 판정합니다.
                    4. **MACD 0선 + RSI 50 동조**:
                       - **추세 동조**: $RSI > 50$ (상대 강도 강세)과 $MACD > Signal$ (0선 위 골든크로스)이 동시에 형성될 때 상승 가속 구간으로 판정합니다.
                    """)
                st.dataframe(elite_breakdown_df[["기법", "현재판정", "점수", "신호", "판단근거", "대응"]], use_container_width=True, hide_index=True)
            st.markdown("**도입 로직 체크리스트**")
            with st.popover("❓ 도입 로직 체크리스트 항목 상세 정의 보기"):
                st.markdown("""
                #### 📋 도입 로직 체크리스트 항목 설명
                - **영역**: 해당 기술 지표의 명칭 (예: 볼린저밴드, 일목균형표, DMI, ADX, CCI, MACD, RSI, 거래량).
                - **핵심 이론**: 기법 창시자 및 채널 내에서 강조하는 핵심 기법 이론 설명.
                - **앱 로직**: 기법 판정을 위해 본 퀀트 시스템 내부에서 계산하는 정량적 조건 수식.
                - **매매 적용**: 수식 만족 시 트레이더가 실제로 오더 가이드(체크리스트) 및 자금 배정에 연동하는 매매 가이드라인.
                """)
            st.dataframe(pd.DataFrame(ELITE_THEORY_LOGIC_ROWS), use_container_width=True, hide_index=True)
            st.caption("참고: YouTube 채널 전체 원문을 자동 학습/복제한 것이 아니라, 사용자가 요청한 엘리트형 기술분석 원칙을 앱에서 검토 가능한 규칙 기반 로직으로 구조화한 것입니다. 빠진 규칙이 있으면 알려주시면 항목을 추가하겠습니다.")
    fig_main = render_main_chart(df, ind, f"{display_name} · 메인 차트", show_bb=show_main_bb, show_sr=show_main_sr, show_pivot=show_main_pivot, show_price_labels=show_main_labels, show_vp=show_main_vp, main_fib=main_fib, touch_map=touch_map, mobile=compact_mode, candle_type=candle_type, show_supertrend=show_main_supertrend, show_squeeze=show_main_squeeze, show_ichimoku=show_main_ichimoku, show_keltner=show_main_keltner, show_donchian=show_main_donchian, show_psar=show_main_psar, show_avwap=show_main_avwap, show_zlema=show_main_zlema, show_chandelier=show_main_chandelier, show_cpr=show_main_cpr)
    render_figure_export_buttons(fig_main, f"{display_name}_main_chart")
    render_draggable_plotly_chart(fig_main, use_container_width=True)
    render_info_lines("메인차트 현재 해설", build_main_chart_commentary(display_name, trend_ctx, regime, trade_plan, scenario, flow_bias, focus_fib, unit, analysis_reliability), icon="🧭")
    st.divider()
    # ── [고도화] 엘리트 마스터 전용 기술 분석 차트를 상시 출력하여 가독성과 유용성 극대화 ──
    render_section_title("🎓 엘리트 마스터 전용 종합 지표 차트", "일목균형표 구름대·기준선·DMI/ADX·볼린저 스퀴즈·CCI+BI 수급·MACD 0선/RSI 50선 입체 동조를 별도 차트로 항시 확인하고 전략에 활용합니다.")
    fig_elite_tech = render_elite_technique_charts(df, ind, display_name, unit, mobile=compact_mode)
    if fig_elite_tech is not None:
        render_figure_export_buttons(fig_elite_tech, f"{display_name}_elite_technique_chart")
        render_draggable_plotly_chart(fig_elite_tech, use_container_width=True)
        render_chart_box_meaning_panel("elite", expanded=True, technical_lines=build_elite_chart_commentary(elite_model, elite_breakdown_rows), conclusion=f"엘리트 모델 판정: {elite_model.get('grade', 'N/A')} · 액션 {elite_model.get('action', '확인 필요')}")
        render_info_lines("엘리트 마스터 지표 차트 실시간 해설", build_elite_chart_commentary(elite_model, elite_breakdown_rows), icon="🎓")
    else:
        st.info("지표 차트를 표시할 데이터가 부족합니다.")
    st.divider()

# ═══ TAB 2: FIB MASTER ═══
with tabs[1]:
    render_section_title("피보나치 핵심 반응 요약")
    
    # ── [HTS 고도화] 피보나치 요약 카드 도움말 및 전문가 평가 빌드 ──
    fib_temp_help = f"🧭 **자동 피보나치 채널 템플릿: {fib_template['name']}**\n\n"
    fib_temp_help += "#### 📊 1. 산출 공식 및 이론 설명\n"
    fib_temp_help += "최근 시장 파동의 폭(고점-저점)과 기간을 추적하여 알맞은 차트 해석 템플릿(상승 수렴, 하락 채널, 박스권 피봇 등)을 자동으로 지정합니다.\n\n"
    fib_temp_help += f"- 최근 최고가 (`high`) = **{fmt_price(main_fib['high'])}{unit}**\n"
    fib_temp_help += f"- 최근 최저가 (`low`) = **{fmt_price(main_fib['low'])}{unit}**\n"
    fib_temp_help += f"- 파동 전체 폭 (`range`) = **{fmt_price(main_fib['range'])}{unit}**\n\n"
    fib_temp_help += f"#### 👨‍🔬 2. 주식 전문가 입장의 평가\n"
    fib_temp_help += f"현재 파동 폭 {fmt_price(main_fib['range'])}{unit} 은 `{'대형 추세 스윙 구간' if main_fib['range'] > last_close_val * 0.15 else '단기 박스권 횡보 구간'}`으로 해석됩니다. 채택된 템플릿 **'{fib_template['name']}'** 은 {fib_template['summary']} 전술에 맞춤 설계되어 진입 신뢰도가 우수합니다."

    fib_focus_help = f"🎯 **최중요 피보나치 비율 레벨: Fib {focus_fib['ratio'] if focus_fib else 'N/A'}**\n\n"
    fib_focus_help += "#### 📊 1. 산출 공식 및 수치 대입 근거\n"
    fib_focus_help += "현재가에 가장 가깝게 붙어 있어 강력한 지지선 또는 저항선 역할을 하는 피보나치 요충 레벨을 검출합니다.\n"
    fib_focus_help += f"- 공식: `Fib Price` = `Low` + `Range` × `Ratio`\n"
    if focus_fib:
        fib_focus_help += f"  - 대입: `{main_fib['low']} + {main_fib['range']} × {focus_fib['ratio']}` = **{fmt_price(focus_fib['price'])}{unit}**\n"
        fib_focus_help += f"  - 현재가 대비 이격률 = **{((focus_fib['price']/last_close_val)-1)*100:+.2f}%**\n\n"
        fib_focus_help += "#### 👨‍🔬 2. 수치 기반 실시간 정성 평가\n"
        if focus_fib['price'] <= last_close_val:
            fib_focus_help += f"🟢 현재 주가 아래에 위치한 강력한 **지지대(Support)** 역할입니다. 주가 하락 시 **{fmt_price(focus_fib['price'])}{unit}** 레벨의 지지 지지력을 확인한 후 매입량을 확대하는 눌림목 분할 진입이 현명합니다."
        else:
            fib_focus_help += f"🔴 현재 주가 위에 자리 잡은 강력한 **저항대(Resistance)** 역할입니다. 이 가격선 **{fmt_price(focus_fib['price'])}{unit}** 부근에서 매물 저항과 차익 실현 출회가 예상되므로 무리한 추격 매수를 지양하십시오."
    else:
        fib_focus_help += "  - 현재 요충 비율이 탐지되지 않았습니다."

    fib_conf_help = f"🔗 **컨플루언스 지지/저항 중첩 수: {len(confluence)}개**\n\n"
    fib_conf_help += "#### 📊 1. 중첩 연산 공식 및 원리\n"
    fib_conf_help += "피보나치 되돌림 비율과 이전의 전고점/전저점 매물대, 그리고 볼린저 밴드 이격 가격이 0.5% 내로 극도로 촘촘하게 겹치는 구간의 개수를 세어 지지/저항의 세기를 채점합니다.\n\n"
    fib_conf_help += f"현재 이 종목에서 촘촘히 겹치는 수평 밀집선 개수는 **{len(confluence)}개**가 포착되었습니다.\n\n"
    fib_conf_help += "#### 👨‍🔬 2. 수치 기반 실시간 정성 평가\n"
    if len(confluence) >= 3:
        fib_conf_help += f"🟢 **[평가: 초강력 지지/저항 장벽 형성]** 중첩된 기술선이 {len(confluence)}개로 매우 밀집되어 있어, 주가 하락 시 강력한 하방 방어벽 역할을 해줄 것입니다. 매매 진입 시의 손절 위험률이 크게 낮아집니다."
    else:
        fib_conf_help += "🟡 **[평가: 일반 지지력 수준]** 중첩된 두께가 다소 얕아, 돌파 및 이탈 움직임이 가볍게 나타날 수 있습니다. 매물대 지지 여부를 다른 지표와 병행해 점검해야 합니다."

    fib_ext_help = f"🚀 **상방 피보나치 확장 목표가: {fmt_price(main_fib['ext_up'][1.272])}{unit}**\n\n"
    fib_ext_help += "#### 📊 1. 확장 목표 비율 공식 및 수치 대입\n"
    fib_ext_help += "주가가 이전 고점을 뚫고 날아가는 엘리어트 3파 또는 강력한 모티브 상승동력이 나올 때, 도달 가능한 통계적 목표 비율(1.272배 및 1.618배)을 추정합니다.\n"
    fib_ext_help += f"- 공식 1 (1.272 확장): `Low + Range * 1.272` = **{fmt_price(main_fib['ext_up'][1.272])}{unit}**\n"
    fib_ext_help += f"- 공식 2 (1.618 확장): `Low + Range * 1.618` = **{fmt_price(main_fib['ext_up'][1.618])}{unit}**\n\n"
    fib_ext_help += "#### 👨‍🔬 2. 수치 기반 실시간 정성 평가\n"
    fib_ext_help += f"현재 1차 확장 목표가는 `{fmt_price(main_fib['ext_up'][1.272])}{unit}`(상승여력 `+{(main_fib['ext_up'][1.272]/last_close_val - 1)*100:.1f}%`), 최종 2차 목표가는 `{fmt_price(main_fib['ext_up'][1.618])}{unit}`(상승여력 `+{(main_fib['ext_up'][1.618]/last_close_val - 1)*100:.1f}%`) 입니다. 거래량 폭발과 함께 고점을 돌파할 시 이 가격선까지 랠리가 열리는 구간으로 해석됩니다."

    fib_summary_cards = [
        {"icon": "🧭", "title": "자동 템플릿", "value": fib_template["name"], "caption": fib_template["summary"], "help": fib_temp_help, "status": "info"},
        {"icon": "🎯", "title": "최중요 레벨", "value": f"Fib {focus_fib['ratio']}" if focus_fib else "N/A", "caption": f"{fmt_price(focus_fib['price'])}{unit}" if focus_fib else "-", "help": fib_focus_help, "status": "good" if focus_fib else "info"},
        {"icon": "🔗", "title": "컨플루언스 구간 수", "value": str(len(confluence)), "help": fib_conf_help, "status": "good" if confluence else "info"},
        {"icon": "🚀", "title": "상단 확장 목표", "value": f"{fmt_price(main_fib['ext_up'][1.272])}{unit}", "caption": f"1.618 {fmt_price(main_fib['ext_up'][1.618])}{unit}", "help": fib_ext_help, "status": "info"},
    ]
    render_dashboard_cards(fib_summary_cards, cols_per_row=(1 if compact_mode else 4))
    fig_fib = render_fibonacci_chart(df, ind, main_fib, recent_fib, level_table, confluence, touch_map, f"{display_name} · Fibonacci Master", mobile=compact_mode)
    render_figure_export_buttons(fig_fib, f"{display_name}_fibonacci_chart")
    render_draggable_plotly_chart(fig_fib, use_container_width=True)
    render_chart_box_meaning_panel("fibonacci", expanded=True, technical_lines=build_fib_chart_commentary(main_fib, focus_fib, trade_plan, unit), conclusion=f"현재 핵심 피보 기준: {focus_fib.get('ratio', 'N/A')} · {fmt_price(focus_fib.get('price', last))}{unit} 부근 반응 확인")
    render_info_lines("피보나치 차트 해설", build_fib_chart_commentary(main_fib, focus_fib, trade_plan, unit), icon="🧬")
    st.divider()
    level_show = level_table.copy()
    level_show["가격"] = level_show["가격"].map(lambda x: f"{x:,.0f}{unit}")
    level_show["현재가 괴리(%)"] = level_show["현재가 괴리(%)"].map(lambda x: f"{x:+.2f}%")
    with st.popover("❓ 피보나치 매물대 종합 데이터 정의 및 공식 보기"):
        st.markdown(f"""
        #### 🧬 피보나치 매물대 종합 데이터 설명
        1. **레벨명 (Level)**: 
           - **스윙 고가/저가** 또는 피보나치 주요 비율구간(0.236, 0.382, 0.500, 0.618, 0.786, 1.000) 및 확장 목표치(1.272, 1.618)를 식별하는 레벨 이름입니다.
        2. **가격 (Price)**:
           - **공식**: `Low + (Range * Ratio)`
           - 대입: 스윙 최저가(`low`) = **{fmt_price(main_fib['low'])}{unit}**, 총 스윙 폭(`range`) = **{fmt_price(main_fib['range'])}{unit}** 일 때 각 비율을 곱해 도출됩니다.
        3. **현재가 괴리(%)**:
           - **공식**: `((레벨 가격 / 현재가) - 1) * 100%`
           - 대입: 현재가 = **{fmt_price(last_close_val)}{unit}** 일 때의 괴리 퍼센트 비율입니다.
        4. **구분 (Type)**:
           - 현재가 대비 지지선(`Support`, 현재가 이하) 또는 저항선(`Resistance`, 현재가 초과) 여부를 자동으로 정렬/구분합니다.
        """)
    st.dataframe(level_show, use_container_width=True, hide_index=True)

# ═══ TAB 3: ELLIOTT WAVE ═══
with tabs[2]:
    render_elliott_tab(df, ind, display_name, unit, is_kr, compact_mode, current_price=last, atr=float(ind['atr'].iloc[-1]), P=P, FONT_MONO=FONT_MONO, esc=esc, fmt_price=fmt_price, st=st, go=go, make_subplots=make_subplots, render_section_title=render_section_title, render_report_card=render_report_card, render_info_lines=render_info_lines, render_dashboard_cards=render_dashboard_cards, render_kpi_cards=render_kpi_cards, render_figure_export_buttons=render_figure_export_buttons, calc_atr=calc_atr, build_pivot_candidates=build_pivot_candidates, filter_pivots_for_krx=filter_pivots_for_krx, detect_local_extrema=detect_local_extrema)

# ═══ TAB 4: COMPANY ANALYSIS ═══
with tabs[3]:
    render_company_analysis_tab(symbol=fund_symbol, display_name=display_name, is_kr=is_kr, unit=unit, current_price=last, P=P, FONT_MONO=FONT_MONO, fmt_price=fmt_price, abbreviate_num=abbreviate_num, esc=esc, render_section_title=render_section_title, render_dashboard_cards=render_dashboard_cards, render_kpi_cards=render_kpi_cards, render_report_card=render_report_card, render_info_lines=render_info_lines, compact_mode=compact_mode)

# ═══ TAB 5: AI REPORT ═══
with tabs[4]:
    render_section_title("기관 리서치 스타일 종합 리포트")
    render_dashboard_cards([
        {"icon": "🏛", "title": "최종 결론", "value": institutional_memo["conclusion"], "caption": f"시그널 {trade_plan['signal_grade']}등급", "status": "good" if trade_plan['signal_grade'] in ['A', 'B'] else 'warn'},
        {"icon": "🏷", "title": "투자등급", "value": f"{investment_rating['grade']} ({investment_rating['eng']})", "caption": investment_rating['desc'], "status": 'good' if investment_rating['eng'] in ['Strong Buy', 'Buy'] else 'warn'},
        {"icon": "🤝", "title": "컨플루언스", "value": f"{confluence_score['score']:.1f}", "caption": confluence_score['label'], "status": 'good' if confluence_score['score'] >= 70 else 'warn'},
    ], cols_per_row=(1 if compact_mode else 3))
    render_info_lines("투자포인트", institutional_memo["investment_points"], icon="✅")
    render_info_lines("리스크 요인", institutional_memo["risks"], icon="⚠️")
    render_info_lines("체크리스트", institutional_memo["checklist"], icon="📋")
    render_section_title("리포트 내보내기")
    pdf_bytes = text_to_pdf_bytes(f"{display_name} 분석 리포트", analysis_exports['txt'])
    d1, d2, d3 = st.columns(3)
    d1.download_button("📄 TXT 리포트 다운로드", data=analysis_exports['txt'], file_name=f"{display_name}_analysis_report.txt", mime="text/plain", use_container_width=True)
    d2.download_button("🌐 HTML 리포트 다운로드", data=analysis_exports['html'], file_name=f"{display_name}_analysis_report.html", mime="text/html", use_container_width=True)
    if pdf_bytes is not None:
        d3.download_button("🧾 PDF 리포트 다운로드", data=pdf_bytes, file_name=f"{display_name}_analysis_report.pdf", mime="application/pdf", use_container_width=True)
    for sec in commentary_sections:
        render_report_card(sec["title"], sec["body"], icon="🧠")

# ═══ TAB 6: MULTI FACTOR ═══
with tabs[5]:
    left, right = st.columns([1, 1])
    with left:
        render_draggable_plotly_chart(factor_radar(factors, fib_score), use_container_width=True)
        render_chart_box_meaning_panel("multifactor", expanded=False, technical_lines=[f"모멘텀 {factors['momentum']:.0f}점 · 거래량 {factors['volume']:.0f}점 · 타이밍 {factors['timing']:.0f}점", f"재무 {factors['quality']:.0f}점 · 밸류 {factors['value']:.0f}점 · 피보나치 {fib_score:.0f}점"], conclusion="여러 팩터가 같은 방향으로 정렬될수록 신뢰도가 높습니다.")
        st.divider()
    with right:
        render_section_title("요소별 점수")
        for name, val, desc in [("모멘텀", factors["momentum"], "상승 힘"), ("거래량", factors["volume"], "거래 활성도"), ("타이밍", factors["timing"], "진입 시점"), ("재무", factors["quality"], "기본 체력"), ("밸류", factors["value"], "저평가 여부"), ("피보나치", fib_score, "파동 위치")]:
            with st.container(border=True):
                st.metric(name, f"{val:.1f}", label_visibility="collapsed")
                st.progress(max(0.0, min(100.0, float(val))) / 100.0)
                st.caption(desc)

    # ── [HTS 고도화] 멀티팩터 수치별 전문가 분석 및 전술 처방 신설 ──
    st.markdown("<h4 style='color:#38bdf8; margin-top:1.2rem;'>🧠 멀티팩터 계량 모형 종합 진단 & 전문가 전술 처방</h4>", unsafe_allow_html=True)
    st.caption("6대 핵심 퀀트 축(모멘텀/거래량/타이밍/재무/밸류/피보나치)의 점수를 입체적으로 진단하고 최적의 가치를 판단합니다.")
    
    strong_factors = []
    weak_factors = []
    
    factor_mapping = [
        ("모멘텀", factors["momentum"], "상승 추세의 세기와 속도가 매우 우수합니다. 관성 법칙에 의해 당분간 추가 상승 랠리가 유효합니다.", "단기 추세 동력을 상실한 횡보 또는 하락 압박 국면입니다."),
        ("거래량", factors["volume"], "대량 거래와 함께 에너지가 집중되어 수급 신뢰도가 높습니다.", "거래량 침체로 인해 지지나 돌파 신호의 힘이 제한적입니다."),
        ("타이밍", factors["timing"], "과매도권 반등 또는 밴드 스퀴즈 돌파 등 즉각적인 진입 요충지입니다.", "이격도가 과도하여 단기 추격 매입 시 상방 리스크가 가중됩니다."),
        ("재무", factors["quality"], "ROE 및 자본구조 건전성이 매우 뛰어나 장기 투자 안전판을 지녔습니다.", "펀더멘털 수익성이 저하되어 있어 중장기적 기초 체력이 취약합니다."),
        ("밸류", factors["value"], "계량 밸류에이션 모델상 절대/상대 가치 대비 극심한 저평가 상태입니다.", "시장 기대감이 이미 주가에 선반영되어 고평가 밸류 배수를 보입니다."),
        ("피보나치", fib_score, "스윙 파동 최하단 부근 또는 신뢰도 높은 되돌림 지지대 영역에 있습니다.", "파동 최고점 부근에 도달해 상방 매물대 저항 압력이 거셉니다.")
    ]
    
    for f_name, score, s_desc, w_desc in factor_mapping:
        if score >= 65:
            strong_factors.append(f"✅ **{f_name} ({score:.1f}점)**: {s_desc}")
        elif score < 45:
            weak_factors.append(f"❌ **{f_name} ({score:.1f}점)**: {w_desc}")
            
    with st.container(border=True):
        fL, fR = st.columns(2)
        with fL:
            st.markdown("🟢 **현재 모형상 강점 요인 (Strengths)**")
            if strong_factors:
                for sf in strong_factors:
                    st.write(sf)
            else:
                st.caption("현재 65점 이상의 강력한 특성을 보이는 멀티팩터 항목이 없습니다.")
        with fR:
            st.markdown("🔴 **현재 모형상 약점/리스크 요인 (Weaknesses)**")
            if weak_factors:
                for wf in weak_factors:
                    st.write(wf)
            else:
                st.caption("현재 45점 미만의 불안정한 멀티팩터 리스크 항목이 없습니다. (안전 상태)")

# ═══ TAB 7: RISK & SIGNALS ═══
with tabs[6]:
    render_section_title("실전형 매수/매도 시그널")
    risk_cards = [
        {"icon": "🎯", "title": "현재 시그널", "value": f"{trade_plan['signal_grade']} 등급", "caption": trade_plan['action'], "status": "good" if trade_plan['signal_grade'] in ["A", "B"] else "warn" if trade_plan['signal_grade'] == "C" else "bad"},
        {"icon": "🧯", "title": "방어선", "value": f"손절 {fmt_price(trade_plan['stop'])}{unit}", "caption": f"1차 지지 {fmt_price(trade_plan['support1'])}{unit}", "status": "warn"},
        {"icon": "🚀", "title": "목표가 체계", "value": f"1차 {fmt_price(trade_plan['target1'])}{unit}", "caption": f"2차 {fmt_price(trade_plan['target2'])}{unit} · 3차 {fmt_price(trade_plan['target3'])}{unit}", "status": "good" if trade_plan['rr1'] >= 1 else "warn"},
    ]
    render_dashboard_cards(risk_cards, cols_per_row=(1 if compact_mode else 3))
    ps = position_sizing
    # ── [HTS 고도화] 포지션 사이징 카드에 정밀 수식 대입 및 가이드 전수 오버레이 ──
    atr_val = float(ind["atr"].iloc[-1])
    last_close_val = float(ind["close"].iloc[-1])
    stop_val = float(trade_plan["stop"])
    
    # 1% 리스크 최대 매수 도움말
    max_shares_help = f"🛡️ 1% 리스크 최대 매수 수량: **{ps['max_shares']:,} 주**\n\n"
    max_shares_help += "**📊 자산 보호 1% 룰 공식 및 수치 대입:**\n"
    max_shares_help += "계좌의 1%에 해당하는 리스크 손실액만 감수하고, 손절 도달 시 총 손실이 제한되도록 수량을 계산합니다.\n"
    max_shares_help += "공식 1: `Risk Amount` = `계좌 잔고 (1,000만원)` × `1%` = **100,000원**\n"
    max_shares_help += f"공식 2: `Risk Per Share` = `현재가` - `손절가` = **{fmt_price(abs(last_close_val - stop_val))}{unit}**\n"
    max_shares_help += "공식 3: `Max Shares` = `Risk Amount` / `Risk Per Share`\n\n"
    max_shares_help += f"- 대입: `100,000` / `{abs(last_close_val - stop_val):.2f}` = **{ps['max_shares']:,} 주**\n"
    max_shares_help += f"- 최대 진입 자금: `{ps['max_shares']:,} 주` × `{last_close_val:,.0f}{unit}` = **{fmt_price(ps['max_investment'])}{unit}**"

    # Kelly 최적 비중 도움말
    kelly_help = f"📊 Kelly 최적 수량: **{ps['kelly_shares']:,} 주** (최적 비율: **{ps['kelly_pct']:.1f}%**)\n\n"
    kelly_help += "**📊 켈리 공식 및 Half-Kelly 수치 대입:**\n"
    kelly_help += "수익 기댓값과 손익비를 종합하여 계좌 파산을 방지하는 최적 베팅 비율을 계산하고 보수성을 위해 0.5배(Half-Kelly)를 사용합니다.\n"
    kelly_help += "공식 1: `Kelly %` = `승률` - `(1 - 승률) / 손익비`\n"
    kelly_help += "  - 승률 가정: `55.0%` (기본값)\n"
    kelly_help += "  - 손익비 (`rr_ratio`): **1.5배**\n"
    kelly_help += f"  - 계산: `0.55 - (1 - 0.55) / 1.5` = **{ps['kelly_pct']/100:.3f}** (Half-Kelly 적용 시 **{ps['kelly_pct']*0.5:.1f}%**)\n"
    kelly_help += "공식: `kelly_shares` = `(Shares * Kelly %)`\n\n"
    kelly_help += f"- 대입: `10,000,000` × `{ps['kelly_pct']*0.5/100:.4f}` / `{last_close_val:,.0f}` = **{ps['kelly_shares']:,} 주**"

    # ATR 권장 손절폭 도움말
    atr_stop_help = f"📏 ATR 권장 손절폭: **현재가 - ATR × 2.0** = **{fmt_price(ps['atr_stop_medium'])}{unit}**\n\n"
    atr_stop_help += "**📊 변동성 지표(ATR) 기반 손절 범위 공식:**\n"
    atr_stop_help += "시장 변동성인 ATR의 배수를 이용해 노이즈에 의해 쉽게 털리지 않는 지점의 버퍼를 제공합니다.\n"
    atr_stop_help += f"- 현재 가격 = **{fmt_price(last_close_val)}{unit}**\n"
    atr_stop_help += f"- 현재 변동성 (`ATR`) = **{fmt_price(atr_val)}{unit}**\n\n"
    atr_stop_help += f"1. 보수적 (타이트): `price` - `ATR × 1.5` = `{last_close_val} - {atr_val} × 1.5` = **{fmt_price(last_close_val - atr_val * 1.5)}{unit}**\n"
    atr_stop_help += f"2. 중간 (표준형): `price` - `ATR × 2.0` = `{last_close_val} - {atr_val} × 2.0` = **{fmt_price(ps['atr_stop_medium'])}{unit}**\n"
    atr_stop_help += f"3. 넓은범위 (추세): `price` - `ATR × 3.0` = `{last_close_val} - {atr_val} × 3.0` = **{fmt_price(last_close_val - atr_val * 3.0)}{unit}**"

    render_dashboard_cards([
        {"icon": "🛡", "title": "1% 리스크 최대 매수", "value": f"{ps['max_shares']:,} 주", "caption": f"투자금 {abbreviate_num(ps['max_investment'])}{unit}", "help": max_shares_help, "status": "info"},
        {"icon": "📊", "title": "Kelly 최적 비중", "value": f"{ps['kelly_shares']:,} 주", "caption": f"Kelly %: {ps['kelly_pct']:.1f}%", "help": kelly_help, "status": "info"},
        {"icon": "📏", "title": "ATR 권장 손절폭", "value": f"{fmt_price(ps['atr_stop_medium'])}{unit}", "caption": f"보수적: {fmt_price(ps['atr_stop_conservative'])}{unit}", "help": atr_stop_help, "status": "info"},
    ], cols_per_row=(1 if compact_mode else 3))
    render_kpi_cards([
        {"title": "눌림 진입가", "value": f"{fmt_price(trade_plan['dip_entry'])}{unit}", "mode": "metric"},
        {"title": "돌파 진입가", "value": f"{fmt_price(trade_plan['breakout_entry'])}{unit}", "mode": "metric"},
        {"title": "손익비(RR1)", "value": f"{trade_plan['rr1']:.2f}배", "mode": "metric"},
        {"title": "RSI 다이버전스", "value": str(rsi_divergence.get('type', 'None')).upper(), "mode": "metric"},
    ], cols_per_row=(2 if compact_mode else 4))
    for sev, icon, msg in alerts:
        if sev == "hot": st.error(f"{icon} {msg}")
        elif sev == "warn": st.warning(f"{icon} {msg}")
        elif sev == "ok": st.success(f"{icon} {msg}")
        else: st.info(f"{icon} {msg}")

# ═══ TAB 8: SCENARIOS ═══
with tabs[7]:
    render_section_title("시나리오 대시보드")
    scenario_cards = [
        {"icon": "📈", "title": "상승 시나리오", "value": f"{scenario['bull_prob']:.0f}%", "caption": f"{fmt_price(scenario['bull_low'])} ~ {fmt_price(scenario['bull_high'])}{unit}", "status": "good"},
        {"icon": "➡️", "title": "횡보 시나리오", "value": f"{scenario['base_prob']:.0f}%", "caption": f"{fmt_price(scenario['base_low'])} ~ {fmt_price(scenario['base_high'])}{unit}", "status": "warn"},
        {"icon": "📉", "title": "하락 시나리오", "value": f"{scenario['bear_prob']:.0f}%", "caption": f"{fmt_price(scenario['bear_low'])} ~ {fmt_price(scenario['bear_high'])}{unit}", "status": "bad"},
    ]
    render_dashboard_cards(scenario_cards, cols_per_row=(1 if compact_mode else 3))
    render_draggable_plotly_chart(scenario_bar(scenario), use_container_width=True)
    render_chart_box_meaning_panel("scenario", expanded=False, technical_lines=[f"상승 {scenario['bull_prob']:.0f}% · 횡보 {scenario['base_prob']:.0f}% · 하락 {scenario['bear_prob']:.0f}%"], conclusion="가장 높은 확률의 시나리오를 기본 대응으로 두되, 반대 시나리오의 가격선을 반드시 확인합니다.")
    
    # ── [HTS 고도화] 시나리오 분석 전문가 해설 신설 ──
    st.markdown("<h4 style='color:#38bdf8; margin-top:1.2rem;'>🔮 몬테카를로 모의 연산 시나리오 전문가 판정</h4>", unsafe_allow_html=True)
    st.caption("향후 10일간 가격 행동 패턴을 10,000회 모의 연산하여 예측된 확률에 기초한 전략적 종합 평가입니다.")
    
    sc_bull = scenario['bull_prob']
    sc_bear = scenario['bear_prob']
    sc_base = scenario['base_prob']
    
    with st.container(border=True):
        if sc_bull > sc_bear + 15:
            st.markdown(f"### 🟢 **[종합 판정: 상승 편향 지배적 장세 (Bullish Bias)]**")
            st.write(f"현재 상승 확률이 **{sc_bull:.0f}%**로 하락 확률(**{sc_bear:.0f}%**) 대비 무려 **{sc_bull-sc_bear:.0f}%** 나 압도적으로 우세합니다. "
                     f"시장 수급이 강하게 뒷받침되고 있으며 이평 정배열 모멘텀에 올라탄 형태입니다. "
                     f"주가가 단기 하락하는 구간은 매도 목적이 아닌 우량한 평단가를 확보하기 위한 **강력 분할 매수 타임**으로 삼는 것이 타당합니다.")
        elif sc_bear > sc_bull + 15:
            st.markdown(f"### 🔴 **[종합 판정: 하락 리스크 가중 장세 (Bearish Bias)]**")
            st.write(f"현재 하락 확률이 **{sc_bear:.0f}%**로 상승 확률(**{sc_bull:.0f}%**) 대비 무려 **{sc_bear-sc_bull:.0f}%** 우위에서 시장을 강하게 압박하고 있습니다. "
                     f"주요 되돌림 지지선의 붕괴 징후가 포착되었으며 매도 세력의 출회가 주도권을 잡았습니다. "
                     f"신규 매수는 절대 삼가고, 보유자는 절대 방어 가격선 붕괴 시 기계적 익절 및 손절 방어를 통해 자산을 보호해야 할 위험 경계 구간입니다.")
        else:
            st.markdown(f"### 🟡 **[평가: 박스권 방향성 탐색 균형 장세 (Sideways-Balanced)]**")
            st.write(f"상승 확률(**{scenario['bull_prob']:.0f}%**)과 하락 확률(**{scenario['bear_prob']:.0f}%**)의 편차가 10% 미만으로 팽팽히 길항하는 균형 장세입니다. "
                     f"가격은 정해진 범주 내에서 제한적인 횡보(박스권)를 보일 가능성이 높으며 방향성이 결정되지 않았습니다. "
                     f"섣부른 방향 예측 베팅은 큰 이탈 리스크를 동반하므로, 확실한 돌파 가격선이나 지지 가격 도달 시 분할 진입하는 가격 밴드 대응이 탁월합니다.")
    st.divider()

# ═══ TAB 9: ALERTS ═══
with tabs[8]:
    render_section_title("알림 대시보드")
    hot_cnt = sum(1 for x in alerts if x[0] == 'hot')
    warn_cnt = sum(1 for x in alerts if x[0] == 'warn')
    alert_cards = [
        {"icon": "🔴", "title": "긴급 경보 수", "value": str(hot_cnt), "status": "bad" if hot_cnt > 0 else "info"},
        {"icon": "🟡", "title": "주의 경보 수", "value": str(warn_cnt), "status": "warn" if warn_cnt > 0 else "info"},
        {"icon": alerts[0][1] if alerts else "ℹ️", "title": "대표 알림", "value": (alerts[0][2][:30] + "...") if alerts else "없음", "status": "info"},
    ]
    render_dashboard_cards(alert_cards, cols_per_row=(1 if compact_mode else 3))
    
    st.markdown("<h4 style='color:#ff4d6d; margin-top:1.2rem;'>🚨 긴급 경보 실시간 발령 현황</h4>", unsafe_allow_html=True)
    hot_alerts = [x for x in alerts if x[0] == "hot"]
    if hot_alerts:
        for _, icon, msg in hot_alerts:
            st.error(f"{icon} **[긴급 리스크]**: {msg}")
    else:
        st.success("✅ 감지된 긴급 경보가 없습니다. 시장 및 거래 상황이 매우 안전합니다.")
        
    st.markdown("<h4 style='color:#ffd166; margin-top:1.2rem;'>⚠️ 실시간 주의 알림 / 시그널 모니터링</h4>", unsafe_allow_html=True)
    warn_alerts = [x for x in alerts if x[0] == "warn"]
    if warn_alerts:
        for _, icon, msg in warn_alerts:
            st.warning(f"{icon} **[주의 알림]**: {msg}")
    else:
        st.info("ℹ️ 감지된 주의 신호가 없습니다. 정상 범위 내에서 횡보 중입니다.")
        
    st.markdown("<h4 style='color:#38bdf8; margin-top:1.2rem;'>ℹ️ 일반 수급 & 펀더멘털 보정 참고 정보</h4>", unsafe_allow_html=True)
    info_alerts = [x for x in alerts if x[0] not in ["hot", "warn"]]
    if info_alerts:
        for _, icon, msg in info_alerts:
            st.info(f"{icon} **[참고 정보]**: {msg}")
    else:
        st.caption("참고할 추가 지표 정보가 없습니다.")
        
    watch_rows = [
        {"항목": "메인 0.382", "값": f"{fmt_price(main_fib['levels'][0.382])}{unit}"},
        {"항목": "메인 0.618", "값": f"{fmt_price(main_fib['levels'][0.618])}{unit}"},
        {"항목": "1차 지지", "값": f"{fmt_price(trade_plan['support1'])}{unit}"},
        {"항목": "1차 저항", "값": f"{fmt_price(trade_plan['resist1'])}{unit}"},
        {"항목": "손절가", "값": f"{fmt_price(trade_plan['stop'])}{unit}"},
    ]
    st.dataframe(pd.DataFrame(watch_rows), use_container_width=True, hide_index=True)

# ═══ TAB 10: PORTFOLIO ═══
with tabs[9]:
    render_section_title("포트폴리오 관리")
    with st.expander("➕ 종목 추가 / 수정", expanded=False):
        c1, c2, c3, c4 = st.columns(4)
        pf_name = c1.text_input("종목명", key="pf_name")
        pf_qty = c2.number_input("수량", min_value=1, value=100, key="pf_qty")
        pf_avg = c3.number_input("평단가", min_value=0.0, value=0.0, step=100.0, key="pf_avg")
        pf_cur = c4.number_input("현재가", min_value=0.0, value=0.0, step=100.0, key="pf_cur")
        c5, c6 = st.columns(2)
        if c5.button("추가", key="pf_add") and pf_name and pf_avg > 0:
            st.session_state.portfolio.append({"name": pf_name, "qty": int(pf_qty), "avg": float(pf_avg), "cur": float(pf_cur if pf_cur > 0 else pf_avg)})
            save_portfolio_file(st.session_state.portfolio)
            st.success("종목을 추가했습니다.")
        if c6.button("전체 비우기", key="pf_clear"):
            st.session_state.portfolio = []
            save_portfolio_file([])
            st.info("포트폴리오를 비웠습니다.")
    if st.session_state.portfolio:
        assessed_rows = []
        total_val = 0.0
        for e in st.session_state.portfolio:
            assessed_rows.append(assess_portfolio_position(str(e.get("name", "")), int(e.get("qty", 0)), float(e.get("avg", 0)), float(e.get("cur", 0))))
            total_val += float(e.get("cur", 0)) * int(e.get("qty", 0))
        rebalance = build_rebalance_suggestions(assessed_rows, total_val)
        render_dashboard_cards(rebalance["cards"], cols_per_row=(1 if compact_mode else 3))
        priority_show = pd.DataFrame(assessed_rows).sort_values(["등급", "수익률"], ascending=[True, True]).reset_index(drop=True)
        st.dataframe(priority_show[["종목", "등급", "수익률", "평가손익", "액션"]], use_container_width=True, hide_index=True)
    else:
        st.info("아직 포트폴리오가 비어 있습니다.")

# ═══ TAB 11: TODAY PLAN ═══
with tabs[10]:
    render_section_title("오늘의 매매 플랜")
    plan_cards = [
        {"icon": "🎯", "title": "단기 플랜", "value": f"눌림 {fmt_price(trade_plan['dip_entry'])}{unit}", "caption": f"돌파 {fmt_price(trade_plan['breakout_entry'])}{unit}", "status": "good" if trade_plan['signal_grade'] in ['A', 'B'] else 'warn'},
        {"icon": "🛡", "title": "방어 플랜", "value": f"손절 {fmt_price(trade_plan['stop'])}{unit}", "caption": f"1차 지지 {fmt_price(trade_plan['support1'])}{unit}", "status": "warn"},
        {"icon": "🚀", "title": "목표 플랜", "value": f"1차 {fmt_price(trade_plan['target1'])}{unit}", "caption": f"2차 {fmt_price(trade_plan['target2'])}{unit} · 3차 {fmt_price(trade_plan['target3'])}{unit}", "status": "good" if trade_plan['rr1'] >= 1 else 'warn'},
        {"icon": "🏷", "title": "투자등급", "value": f"{investment_rating['grade']} ({investment_rating['eng']})", "caption": investment_rating['desc'], "status": "good" if investment_rating['eng'] in ['Strong Buy', 'Buy'] else 'warn'},
    ]
    render_dashboard_cards(plan_cards, cols_per_row=(1 if compact_mode else 4))
    render_info_lines("오늘 확인할 체크포인트", [
        f"현재가가 {fmt_price(trade_plan['support1'])}{unit} 위에서 지지를 유지하는지 확인",
        f"돌파 시 {fmt_price(trade_plan['resist1'])}{unit} 상단 종가 안착 여부 확인",
        "거래량이 20봉 평균 대비 유지/증가하는지 확인",
        "외국인·기관 수급이 가격 방향과 동조하는지 확인",
    ], icon="📋")

# ═══ TAB 12: BACKTEST ═══
with tabs[11]:
    render_section_title("전략 백테스트")
    
    st.markdown("""
    #### 🧪 백테스트 탭 역할 및 수치 해설
    본 백테스트 모듈은 **일목균형표 전환선/기준선 골든크로스 및 피보나치 지지 반응 수식**을 활용한 모의 트레이딩 시뮬레이션입니다.
    과거 데이터 전체 기간에 해당 매매 전략을 가상 대입했을 때, 시장 단순 보유 수익률(`Buy & Hold`) 대비 퀀트 알파 전략 수익률이 실제로 초과 이득을 냈는지 정밀 검증하는 역할을 수행합니다.
    """)
    st.divider()

    bt = run_strategy_backtest(df, ind, main_fib)
    bt_cards = [
        {"icon": "📈", "title": "전략 수익률", "value": f"{bt['strategy_return']*100:+.1f}%", "caption": f"단순보유 {bt['buyhold_return']*100:+.1f}%", "status": "good" if bt['strategy_return'] >= bt['buyhold_return'] else 'warn'},
        {"icon": "📉", "title": "최대낙폭", "value": f"{bt['max_dd']*100:.1f}%", "caption": f"승률 {bt['win_rate']:.1f}%", "status": 'good' if bt['max_dd'] > -0.15 else 'warn'},
        {"icon": "⚙️", "title": "거래 횟수", "value": str(bt['trades']), "caption": f"샤프 {bt['sharpe']:.2f}", "status": 'info'},
    ]
    render_dashboard_cards(bt_cards, cols_per_row=(1 if compact_mode else 3))

    # ── [백테스트 차트 고도화] 레전드 시인성 및 매수/매도 신호 표시 ──
    strat_color = P["up"]  # 전략 수익 곡선: 상승색 (한국식)
    bh_color    = P["txt2"]   # 단순보유 곡선: 보조색
    buy_color   = P["up"]   # 매수 신호: 상승색 (한국식)
    sell_color  = P["dn"]   # 매도 신호: 하락색 (한국식)

    fig_bt = go.Figure()

    # 전략 수익 영역 채우기 (시각적 강조)
    fig_bt.add_trace(go.Scatter(
        x=bt['equity'].index, y=bt['equity'],
        mode='lines', name='📈 퀀트 전략',
        line=dict(color=strat_color, width=2.8),
        fill='tozeroy', fillcolor='rgba(255,77,109,0.10)',
        hovertemplate='<b>퀀트 전략</b><br>날짜: %{x}<br>누적 수익: %{y:.3f}배<extra></extra>'
    ))

    # 단순 보유 (Buy & Hold) 곡선
    fig_bt.add_trace(go.Scatter(
        x=bt['buyhold'].index, y=bt['buyhold'],
        mode='lines', name='📦 단순보유 (B&H)',
        line=dict(color=bh_color, width=1.8, dash='dot'),
        hovertemplate='<b>단순보유</b><br>날짜: %{x}<br>누적 수익: %{y:.3f}배<extra></extra>'
    ))

    # 기준선 (1.0 = 원금)
    fig_bt.add_hline(y=1.0, line_color='rgba(255,255,255,0.2)', line_width=1, line_dash='dash')

    # 매수/매도 신호 마커 표시
    if bt.get('trade_dates'):
        buy_xs  = [d[0] for d in bt['trade_dates']]
        sell_xs = [d[1] for d in bt['trade_dates']]
        buy_ys  = [float(bt['equity'].asof(d)) for d in buy_xs]
        sell_ys = [float(bt['equity'].asof(d)) for d in sell_xs]

        fig_bt.add_trace(go.Scatter(
            x=buy_xs, y=buy_ys, mode='markers',
            name='🟢 매수 진입',
            marker=dict(symbol='triangle-up', size=12, color=buy_color,
                        line=dict(color='#ffffff', width=1.2)),
            hovertemplate='<b>매수 진입</b><br>날짜: %{x}<extra></extra>'
        ))
        fig_bt.add_trace(go.Scatter(
            x=sell_xs, y=sell_ys, mode='markers',
            name='🔵 매도 청산' if is_kr else '🔴 매도 청산',
            marker=dict(symbol='triangle-down', size=12, color=sell_color,
                        line=dict(color='#ffffff', width=1.2)),
            hovertemplate='<b>매도 청산</b><br>날짜: %{x}<extra></extra>'
        ))

    # 현재 백테스트 종료 위치 표시 및 전문가 의견
    try:
        _bt_x = bt['equity'].index[-1]
        _bt_y = float(bt['equity'].iloc[-1])
        _bh_y = float(bt['buyhold'].iloc[-1])
        _bt_note = "전략 우위" if _bt_y >= _bh_y else "단순보유 대비 열위"
        fig_bt.add_trace(go.Scatter(x=[_bt_x], y=[_bt_y], mode="markers", text=["NOW"], textposition="top center", marker=dict(symbol="circle", size=14, color=P["accent"], line=dict(color="#fff", width=1.5)), showlegend=False, hovertemplate=f"<b>현재 백테스트 위치</b><br>전략 {_bt_y:.3f}배 / B&H {_bh_y:.3f}배<br>{_bt_note}<extra></extra>"))
        fig_bt.add_annotation(x=_bt_x, y=_bt_y, text=f"<b>📍 현재 전략 위치</b><br>{_bt_y:.3f}배 · {_bt_note}", showarrow=True, arrowhead=2, ax=-60, ay=-45, font=dict(color=P["accent"], size=10, family=FONT_MONO), bgcolor="rgba(5,9,17,0.94)", bordercolor=P["accent"], borderwidth=1.2)
    except Exception:
        pass

    # 차트 제목은 Streamlit으로 별도 표시 → Plotly 내부 title과 legend 겹침 방지
    excess_pct = (bt['strategy_return'] - bt['buyhold_return']) * 100
    excess_color = "#ff4d6d" if is_kr else "#00d4a8"
    st.markdown(
        f"<div style='font-size:13px; font-weight:700; color:{P['accent']}; margin-bottom:4px;'>"
        f"전략 수익 vs 단순보유 &nbsp;|&nbsp; 초과수익 "
        f"<span style='color:{excess_color}'>{excess_pct:+.1f}%p</span></div>",
        unsafe_allow_html=True
    )
    # 백테스트 결과 차트 스타일
    fig_bt.update_layout(
        template='plotly_dark',
        height=480,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor=P['bg_panel'],
        font=dict(color=P['txt'], family=FONT_MONO, size=12),
        margin=dict(l=10, r=10, t=70, b=50),
        yaxis=dict(title='누적 수익 배율 (1.0 = 원금)', tickformat='.2f',
                   gridcolor='rgba(255,255,255,0.06)', title_font=dict(size=11)),
        xaxis=dict(gridcolor='rgba(255,255,255,0.04)'),
        hovermode='x unified',
        title=None,
    )
    fig_bt = add_figure_banner(fig_bt, f"{display_name} 백테스트 성과 곡선", [("퀀트전략", P['accent']), ("단순보유", '#94a3b8'), ("매수/매도", P['up'])], note='전략 수익률과 보유 성과의 초과수익 비교', y=1.02)
    render_draggable_plotly_chart(fig_bt, use_container_width=True)
    render_chart_box_meaning_panel("backtest", expanded=False, technical_lines=[f"전략 수익률: {bt['strategy_return']*100:+.1f}%", f"단순보유 수익률: {bt['buyhold_return']*100:+.1f}%", f"최대낙폭 MDD: {bt['max_dd']*100:.1f}%"], conclusion="과거 성과가 단순보유보다 나은지와 손실폭이 감당 가능한지를 확인합니다.")
    
    with st.container(border=True):
        st.markdown("#### 👨‍🔬 백테스트 최종 결과에 대한 전문 퀀트 평가")
        st_ret = bt['strategy_return']
        bh_ret = bt['buyhold_return']
        m_dd = bt['max_dd']
        
        if st_ret > bh_ret:
            st.write(f"🟢 **[종합 가치 판정: 시장 초과 수익(Alpha) 달성]**")
            st.write(f"과거 시계열상 본 퀀트 알고리즘 전략 수익률(**{st_ret*100:+.1f}%**)은 단순히 사서 들고만 있는 단순보유 수익률(**{bh_ret*100:+.1f}%**) 대비 **{st_ret-bh_ret:+.1f}%p의 탁월한 초과 수익률**을 기록했습니다. "
                     f"특히 최악의 손실폭인 최대낙폭(MDD)은 **{m_dd*100:.1f}%** 수준으로 억제되어 계좌의 변동성을 효율적으로 방어했습니다. "
                     f"**수행 지침**: 실전 트레이딩 적용 시 본 모형의 가치 및 거래 타당성이 충분히 증명된 최상급 전략 구조입니다.")
        else:
            st.write(f"🟡 **[종합 가치 판정: 추세 전환점 관망/전술 보정 필요]**")
            st.write(f"본 알고리즘 전략 수익률(**{st_ret*100:+.1f}%**)이 단순 보유 수익률(**{bh_ret*100:+.1f}%**) 대비 언더퍼폼하거나 수렴해 있습니다. "
                     f"이는 최근 가격대가 방향성이 모호한 극심한 박스권 횡보를 보이면서, 잦은 이평 크로스오버 노이즈로 잦은 손절매(휩소, Whipsaw)가 일어난 영향입니다. "
                     f"**수행 지침**: 횡보 구간이 완전히 돌파되고 강력한 거래량 및 방향성이 형성된 후 본 기법을 본격 기동하는 전술적 완급 조절이 필요합니다.")
    st.divider()
    st.caption("백테스트는 예시 규칙 기반이며, 수수료·슬리피지는 반영하지 않습니다.")

# ═══ TAB 13: SCANNER ═══
with tabs[12]:
    render_section_title("KRX 스캐너")
    
    st.markdown("""
    #### 🔎 실시간 마켓 스캐너 역할 및 비급(秘笈) 활용법
    본 마켓 스캐너는 개별 종목을 하나씩 수동 검색하는 수고를 덜고, **국내 증시(KOSPI / KOSDAQ) 내 유망 후보군 종목들의 기술적/계량적 점수를 실시간으로 전수 전개하고 필터링해 주는 기관급 발굴 장치**입니다.
    
    **💡 3단계 실전 주도주 사냥 활용법:**
    1. **스캔 설정**: 좌측 사이드바 최하단의 `🔍 실시간 마켓 스캐너` 패널을 활성화하고, 대상 시장(예: KOSPI 상위 20등) 및 한계를 설정합니다.
    2. **스캔 실행**: `🔥 실시간 마켓 스캔 실행` 버튼을 누르면, 시스템이 실시간으로 해당 종목의 일목 구름대 상태, CCI/BI 수급, 볼린저 스퀴즈 상태를 채점합니다.
    3. **정렬 및 선취매**: 아래 테이블에 실시간으로 작성된 종합점수 순위표에서 **최고점(A등급 및 70점 이상)을 획득한 대장 종목**의 코드(또는 종목명)를 최상단 메인 검색창에 대입하여 차트를 정밀 검증 후 매매를 조율합니다.
    """)
    st.divider()

    scanner_df = st.session_state.scanner_results.copy()
    if scanner_df is not None and not scanner_df.empty:
        st.dataframe(scanner_df, use_container_width=True, hide_index=True)
    else:
        st.info("사이드바에서 '실시간 마켓 스캐너 활성화' 토글을 켜신 뒤 '🔥 실시간 마켓 스캔 실행' 버튼을 눌러 스캔 순위표를 구동하세요!")

# ═══ TAB 14: PATTERN ANALYSIS ═══
with tabs[13]:
    render_section_title("차트 패턴 분석 (최신성 우선)")
    if best_pattern:
        _stage = best_pattern.get('stage', best_pattern.get('status', '관찰'))
        _bo = best_pattern.get('breakout_info')
        pattern_cards = [
            {"icon": "🧩", "title": "대표 패턴", "value": best_pattern.get('name', 'N/A'), "caption": f"방향 {best_pattern.get('direction','중립')} · 단계 {_stage}", "status": 'good' if best_pattern.get('direction') == '상승' else 'bad' if best_pattern.get('direction') == '하락' else 'info'},
            {"icon": "⏱", "title": "패턴 최신성", "value": f"{best_pattern.get('freshness', 0):.0f}점", "caption": f"완성 후 {best_pattern.get('bars_since_end', '?')}봉 경과", "status": 'info'},
            {"icon": "🎯", "title": "신뢰도", "value": f"{best_pattern.get('confidence',0):.1f}", "status": 'good' if best_pattern.get('confidence', 0) >= 70 else 'warn'},
            {"icon": "🧯", "title": "무효화 기준", "value": f"{fmt_price(best_pattern.get('invalidation', np.nan))}{unit}" if best_pattern.get('invalidation') is not None else "N/A", "status": 'warn'},
        ]
        render_dashboard_cards(pattern_cards, cols_per_row=(1 if compact_mode else 4))
        fig_pattern = render_pattern_chart(df, ind, pattern_result, f"{display_name} · 대표 패턴 차트", mobile=compact_mode)
        render_figure_export_buttons(fig_pattern, f"{display_name}_pattern_chart")
        render_draggable_plotly_chart(fig_pattern, use_container_width=True)
        render_chart_box_meaning_panel("pattern", expanded=True, technical_lines=[f"대표 패턴: {best_pattern.get('name', 'N/A')}", f"방향: {best_pattern.get('direction', '중립')} · 신뢰도 {best_pattern.get('confidence', 0):.1f}점", f"무효화 기준: {fmt_price(best_pattern.get('invalidation', np.nan))}{unit}"], conclusion="패턴은 예측이 아니라 돌파/이탈을 확인해야 할 경계선입니다.")
        
        # ── [HTS 고도화] 차트 패턴 호악재 및 전문가 종합 진단 신설 ──
        st.markdown("<h4 style='color:#38bdf8; margin-top:1.2rem;'>🧩 현재 대표 차트 패턴의 종합 호/악재 진단</h4>", unsafe_allow_html=True)
        
        _dir = best_pattern.get('direction', '중립')
        _conf = best_pattern.get('confidence', 0)
        
        with st.container(border=True):
            if _dir == "상승":
                st.markdown(f"### 🟢 **[종합 판정: 매우 긍정적인 상승 추세 돌파 패턴 (호재)]**")
                st.write(f"현재 탐지된 **'{best_pattern.get('name')}'** 패턴은 주가의 하락세를 완전히 종결짓고 저항 장벽을 강하게 상방 돌파하는 대표적인 **매수 우위의 '호재성' 상승 패턴**입니다. "
                            f"패턴 신뢰도는 **{_conf:.1f}%**로 매우 우수한 수준을 나타내고 있습니다. "
                            f"주가가 무효화 가격인 `{fmt_price(best_pattern.get('invalidation', 0))}{unit}`을 아래로 붕괴하지 않는 한, 상방 랠리 기대감이 매우 강력합니다.")
            elif _dir == "하락":
                st.markdown(f"### 🔴 **[종합 판정: 매우 위험한 하락 이탈 우세 패턴 (악재)]**")
                st.write(f"현재 탐지된 **'{best_pattern.get('name')}'** 패턴은 지지 장벽이 붕괴되어 급락으로 이탈하는 대표적인 **매도 우위의 '악재성' 약세 패턴**입니다. "
                            f"패턴 신뢰도가 **{_conf:.1f}%**로 하방 리스크가 강하게 가중되고 있으므로, 섣부른 매수 진입은 대단히 위험합니다. "
                            f"보유자는 반등 시 비중을 신속히 축소하고, 무효화 기준선인 `{fmt_price(best_pattern.get('invalidation', 0))}{unit}`을 기계적으로 철수 기준으로 고수하십시오.")
            else:
                st.markdown(f"### 🟡 **[종합 판정: 방향성 결정 유보 (중립 패턴)]**")
                st.write(f"현재 탐지된 **'{best_pattern.get('name')}'** 패턴은 아직 방향성이 확정되지 않은 수렴/중립형 패턴입니다. "
                            f"상승/하락의 기운이 대등하게 대치 중이므로 확실히 패턴 완성 및 저항선 이탈이 나타나는 방향을 확인한 후 진입하는 것이 탁월합니다.")
        st.divider()
        render_info_lines("대표 패턴 대응전략", best_pattern.get('strategy', []), icon="🗺")
    else:
        st.info(f"최근 {pattern_max_age}봉 이내에 유효 패턴이 없습니다.")
    if pattern_result and pattern_result.get('patterns'):
        p_rows = []
        for p in pattern_result['patterns']:
            _pbo = p.get('breakout_info')
            p_rows.append({'패턴명': p.get('name'), '방향': p.get('direction'), '단계': p.get('stage', p.get('status')), '신선도': f"{p.get('freshness', 0):.0f}", '신뢰도': f"{p.get('confidence',0):.1f}", '돌파레벨': f"{fmt_price(p.get('breakout', np.nan))}{unit}" if p.get('breakout') is not None else '-', '요약': p.get('summary', '')})
        st.dataframe(pd.DataFrame(p_rows), use_container_width=True, hide_index=True)

# ═══ TAB 14: TEST MODE ═══
with tabs[14]:
    render_section_title("테스트 모드")
    test_report = build_test_mode_report(raw_data, df, ind, st.session_state.scanner_results if isinstance(st.session_state.scanner_results, pd.DataFrame) else pd.DataFrame())
    render_dashboard_cards([
        {"icon": "✅", "title": "정상 항목", "value": str(test_report['summary']['ok']), "status": 'good'},
        {"icon": "⚠️", "title": "경고 항목", "value": str(test_report['summary']['warn']), "status": 'warn' if test_report['summary']['warn'] > 0 else 'good'},
        {"icon": "🛑", "title": "오류 항목", "value": str(test_report['summary']['err']), "status": 'bad' if test_report['summary']['err'] > 0 else 'good'},
    ], cols_per_row=(1 if compact_mode else 3))
    st.dataframe(test_report['checks'], use_container_width=True, hide_index=True)

# ═══ TAB 15: HELP ═══
with tabs[15]:
    render_section_title("앱 내부 도움말")
    render_info_lines("빠른 시작", [
        "사이드바에서 종목과 기간을 선택합니다.",
        "▶ 분석 실행 버튼을 누릅니다.",
        "메인차트 → 피보나치 마스터 → AI 리포트 순으로 보는 것을 추천합니다.",
        "리스크·시그널에서 손절/목표가를 먼저 확인하세요.",
    ], icon="🚀")
    st.code("pip install -r requirements.txt\nstreamlit run app_all_in_one.py", language='bash')
    render_mobile_access_panel()



# ═══ TAB 17: VALUATION UPGRADE ═══
with tabs[16]:
    render_valuation_upgrade_tab(
        symbol=fund_symbol,
        display_name=display_name,
        is_kr=is_kr,
        unit=unit,
        current_price=last,
        P=P,
        FONT_MONO=FONT_MONO,
        fmt_price=fmt_price,
        abbreviate_num=abbreviate_num,
        esc=esc,
        render_section_title=render_section_title,
        render_dashboard_cards=render_dashboard_cards,
        render_kpi_cards=render_kpi_cards,
        render_report_card=render_report_card,
        render_info_lines=render_info_lines,
        compact_mode=compact_mode,
    )

# ═══ TAB 18: MARKET CALENDAR ═══
with tabs[17]:
    render_market_calendar_tab(
        symbol=fund_symbol,
        display_name=display_name,
        is_kr=is_kr,
        render_section_title=render_section_title,
        render_dashboard_cards=render_dashboard_cards,
        compact_mode=compact_mode,
    )

# ═══ TAB 19: CCI+DMI+BI SHORT-TERM STRATEGY ═══
with tabs[18]:
    render_cci_dmi_bi_strategy_tab(df, ind, display_name, unit, compact_mode=compact_mode)

# ═══ TAB 20: INTRADAY SCALPING (분봉 거래대금 단타) ═══
with tabs[19]:
    render_section_title("🔥 엘리트 분봉 거래대금 단타 뷰", "일목 전환선·볼린저 변동성 돌파·DMI 매도 수축·스토캐스틱 침체탈출+거래량 50선 기법을 분봉 스케일에서 실시간 판정합니다.")
    
    col_i1, col_i2 = st.columns(2)
    intra_interval = col_i1.selectbox("분봉 선택", ["5m", "15m", "30m", "1h"], index=1, key="intra_interval")
    intra_period = col_i2.selectbox("조회 기간(일)", ["1d", "5d", "7d"], index=1, key="intra_period")
    
    intra_symbol = fund_symbol
    
    with st.spinner("분봉 실시간 데이터 및 거래대금 수집 중..."):
        idf = download_intraday_data(intra_symbol, interval=intra_interval, period=intra_period)
        
    if idf is not None and not idf.empty:
        # Compute intraday indicators
        i_close = idf["Close"].astype(float)
        i_high = idf["High"].astype(float)
        i_low = idf["Low"].astype(float)
        i_open = idf["Open"].astype(float)
        i_vol = idf["Volume"].astype(float).fillna(0)
        
        # 1) 일목 전환선 (9)
        i_conv = (i_high.rolling(9, min_periods=5).max() + i_low.rolling(9, min_periods=5).min()) / 2
        
        # 2) 볼린저 밴드 (20, 2)
        i_bb_mid = i_close.rolling(20, min_periods=10).mean()
        i_bb_std = i_close.rolling(20, min_periods=10).std().fillna(0)
        i_bb_upper = i_bb_mid + 2.0 * i_bb_std
        i_bb_lower = i_bb_mid - 2.0 * i_bb_std
        
        # 3) 분봉 거래대금 (1억 원 단위 또는 100k USD)
        denom = 100000000 if is_kr else 100000
        unit_text = "억 원" if is_kr else "십만 달러"
        i_val_m = (i_vol * (i_open + i_high + i_low + i_close) / 4) / denom
        
        # 4) 스토캐스틱 슬로우 (5, 3, 3)
        i_low5 = i_low.rolling(5).min()
        i_high5 = i_high.rolling(5).max()
        i_k_raw = (i_close - i_low5) / (i_high5 - i_low5 + 1e-9) * 100
        i_stoch_k = i_k_raw.rolling(3).mean()
        i_stoch_d = i_stoch_k.rolling(3).mean()
        
        # Volume 50-period average
        i_vol50 = i_vol.rolling(50, min_periods=10).mean()
        
        # 5) DMI & ADX
        i_adx, i_plus_di, i_minus_di = calc_adx_wilder(idf, 14)
        
        # Real-time intraday signals
        i_last = float(i_close.iloc[-1])
        i_last_conv = float(i_conv.iloc[-1]) if not i_conv.empty else i_last
        
        tenkan_ok = i_last > i_last_conv
        tenkan_slope = i_conv.iloc[-1] > i_conv.iloc[-3] if len(i_conv) >= 3 else False
        is_9_high = (i_high.iloc[-1] == i_high.rolling(9).max().iloc[-1])
        
        recent_lower_touch = bool((i_close.tail(10) < i_bb_lower.tail(10)).any())
        upper_breakout = i_last > i_bb_upper.iloc[-1]
        bb_explosion = recent_lower_touch and upper_breakout
        
        stoch_gold = i_stoch_k.iloc[-1] > i_stoch_d.iloc[-1] and i_stoch_k.iloc[-2] <= i_stoch_d.iloc[-2] if len(i_stoch_k) >= 2 else False
        stoch_oversold = i_stoch_k.iloc[-1] < 25 or i_stoch_k.iloc[-2] < 25
        vol_spike_50 = i_vol.iloc[-1] > i_vol50.iloc[-1] * 1.5 if len(i_vol50) > 0 else False
        stoch_buy_signal = stoch_gold and stoch_oversold and vol_spike_50
        
        dmi_dry = i_minus_di.iloc[-1] < 10
        dmi_buy_signal = dmi_dry and i_plus_di.iloc[-1] > i_minus_di.iloc[-1] and i_adx.iloc[-1] > i_adx.iloc[-2]
        
        # Render decision boxes
        sc1, sc2, sc3, sc4 = st.columns(4)
        
        if tenkan_ok:
            sc1.success("🟢 일목 전환선 위 (매수 가능)")
            t_msg = "전환선 위 안정적 지지" if not tenkan_slope else "전환선 돌파 및 가속"
            if is_9_high: t_msg += " (최근 9봉 중 최고가 돌파)"
        else:
            sc1.error("🔴 전환선 아래 (매매 절대 금지!)")
            t_msg = "단기 매물대 저항 형성"
        sc1.caption(f"현재가: {fmt_price(i_last)}{unit} / 전환선: {fmt_price(i_last_conv)}{unit}  \n{t_msg}")
        
        if bb_explosion:
            sc2.success("🔥 BB 하단 이탈 후 상단 돌파 (이상급등)")
            b_msg = "반발 매수세 최고조 돌파"
        elif upper_breakout:
            sc2.warning("⚡ 볼린저 상단선 돌파")
            b_msg = "추세 추종 매수 신호"
        else:
            sc2.info("⚖️ 밴드 내 등락/대기")
            b_msg = "변동성 응축 상태"
        sc2.caption(f"상단선: {fmt_price(i_bb_upper.iloc[-1])}{unit}  \n{b_msg}")
        
        if stoch_buy_signal:
            sc3.success("🎯 스토캐스틱 침체탈출 + 거래량 50선")
            s_msg = "주요 세력 입질 거래량 수반"
        elif stoch_gold:
            sc3.info("📈 침체 이탈/크로스")
            s_msg = "단기 추세 전환 과정"
        else:
            sc3.caption("⚖️ 신호 대기")
            s_msg = "침체 돌파 크로스 대기"
        sc3.caption(f"K: {i_stoch_k.iloc[-1]:.1f} / D: {i_stoch_d.iloc[-1]:.1f}  \n평균대비 거래량: {i_vol.iloc[-1]/(i_vol50.iloc[-1]+1e-9):.1f}배  \n{s_msg}")
        
        if dmi_buy_signal:
            sc4.success("🏛️ DMI 매도 수축 + ADX 상승")
            d_msg = "매도세 완전 건조 후 매수 장악"
        elif dmi_dry:
            sc4.warning("🏜️ -DI 10선 이하 (매도벽 건조)")
            d_msg = "매수 유입 시 급등 확률 높음"
        else:
            sc4.info("⚖️ 세력 공방")
            d_msg = "매수/매도 기싸움 중"
        sc4.caption(f"+DI: {i_plus_di.iloc[-1]:.1f} / -DI: {i_minus_di.iloc[-1]:.1f}  \nADX: {i_adx.iloc[-1]:.1f}  \n{d_msg}")
        
        # Plot Intraday Scalping Chart
        st.markdown("### 📊 엘리트 분봉단타 종합 차트 (실시간 멀티 분석)")
        fig_intra = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.06, row_heights=[0.55, 0.22, 0.23])
        
        fig_intra.add_trace(go.Candlestick(
            x=idf.index, open=idf["Open"], high=idf["High"], low=idf["Low"], close=idf["Close"],
            increasing_line_color=P["up"], decreasing_line_color=P["dn"],
            increasing_fillcolor="rgba(255,77,109,0.85)", decreasing_fillcolor="rgba(77,171,247,0.85)",
            showlegend=False, name="분봉가격"
        ), row=1, col=1)
        
        fig_intra.add_trace(go.Scatter(
            x=idf.index, y=i_conv, mode="lines", name="일목 전환선(9)",
            line=dict(color="#fb923c", width=2.4), showlegend=False
        ), row=1, col=1)
        
        fig_intra.add_trace(go.Scatter(x=idf.index, y=i_bb_upper, mode="lines", name="BB 상단", line=dict(color=P["bb"], width=1.1, dash="dot"), showlegend=False), row=1, col=1)
        fig_intra.add_trace(go.Scatter(x=idf.index, y=i_bb_lower, mode="lines", name="BB 하단", line=dict(color=P["bb"], width=1.1, dash="dot"), fill="tonexty", fillcolor="rgba(96,165,250,0.03)", showlegend=False), row=1, col=1)
        fig_intra = add_current_position_marker(fig_intra, idf.index[-1], float(i_close.iloc[-1]), row=1, col=1, label="분봉 현재가", price_fmt=",.0f", opinion=build_current_position_opinion(idf, None, panel="price", value=float(i_close.iloc[-1])))
        
        # Highlight signals on chart
        for i in range(10, len(idf)):
            low_t = (i_close.iloc[i-10:i] < i_bb_lower.iloc[i-10:i]).any()
            upp_b = i_close.iloc[i] > i_bb_upper.iloc[i] and i_close.iloc[i-1] <= i_bb_upper.iloc[i-1]
            if low_t and upp_b:
                fig_intra.add_annotation(
                    x=idf.index[i], y=float(i_high.iloc[i]), xref="x", yref="y",
                    text="<b>💥 BB 치트키 돌파</b>", showarrow=True, arrowhead=2,
                    ax=0, ay=-35, font=dict(color="#ffd166", size=9, family=FONT_MONO),
                    bgcolor="rgba(5,9,17,0.9)", bordercolor="#ffd166", borderwidth=1, row=1, col=1
                )
                
        val_colors = ["rgba(0,212,168,0.72)" if c >= o else "rgba(255,77,109,0.72)" for o, c in zip(idf["Open"], idf["Close"])]
        fig_intra.add_trace(go.Bar(
            x=idf.index, y=i_val_m, name=f"거래대금({unit_text})",
            marker_color=val_colors, showlegend=False
        ), row=2, col=1)
        
        val_threshold = float(i_val_m.quantile(0.92)) if len(i_val_m) > 0 else 10.0
        fig_intra.add_hline(y=val_threshold, line_color="rgba(255,209,102,0.45)", line_width=1.2, line_dash="dash", row=2, col=1)
        fig_intra = add_series_current_marker(fig_intra, idf, i_val_m, row=2, label="현재 거래대금", panel="volume", ind=None, color="#ffd166", price_fmt=",.1f")
        
        fig_intra.add_trace(go.Scatter(x=idf.index, y=i_stoch_k, mode="lines", name="%K", line=dict(color="#38bdf8", width=1.6), showlegend=False), row=3, col=1)
        fig_intra.add_trace(go.Scatter(x=idf.index, y=i_stoch_d, mode="lines", name="%D", line=dict(color="#fb923c", width=1.3, dash="dot"), showlegend=False), row=3, col=1)
        fig_intra = add_series_current_marker(fig_intra, idf, i_stoch_k, row=3, label="현재 Stochastic", panel="momentum", ind=None, color="#38bdf8", price_fmt=",.1f")
        
        for lv, col in [(80, "rgba(255,77,109,0.35)"), (20, "rgba(0,212,168,0.35)")]:
            fig_intra.add_hline(y=lv, line_color=col, line_width=1, line_dash="dash", row=3, col=1)
            
        fig_intra.update_layout(template="plotly_dark", height=820, paper_bgcolor=P["bg_base"], plot_bgcolor=P["bg_panel"], font=dict(color=P["txt"], family=FONT_MONO, size=(INTRA_TUNE['FONT_SIZE_MOBILE'] if compact_mode else INTRA_TUNE['FONT_SIZE_PC'])), margin=dict(l=INTRA_TUNE['MARGIN_LEFT'], r=INTRA_TUNE['MARGIN_RIGHT'], t=INTRA_TUNE['MARGIN_TOP'], b=INTRA_TUNE['MARGIN_BOTTOM']))
        
        for r in [1, 2, 3]:
            fig_intra.update_xaxes(row=r, col=1, showgrid=False, showticklabels=True, tickformatstops=HTS_TICKFORMATSTOPS, automargin=True, tickfont=dict(color=P["txt2"], size=10, family=FONT_MONO))
            fig_intra.update_yaxes(row=r, col=1, gridcolor="rgba(255,255,255,0.07)", tickfont=dict(color=P["txt2"], size=11, family=FONT_MONO))
            
        fig_intra.update_yaxes(title_text="가격 / 전환선", row=1, col=1)
        fig_intra.update_yaxes(title_text=f"거래대금({unit_text})", row=2, col=1)
        fig_intra.update_yaxes(title_text="Stochastic Slow", range=[0, 100], row=3, col=1)
        add_row_banner(fig_intra, "yaxis", "① 분봉 가격·전환선", [("캔들", P["accent"]), ("전환선", "#fb923c"), ("BB", P["bb"])], "단타 가격 구조", font_size=INTRA_TUNE["BANNER_FONT_SIZE"])
        fig_intra = apply_smart_annotation_layout(fig_intra, idf, mobile=compact_mode, reserve_right_rail=True, chart_name="intraday")
        fig_intra = cleanup_old_chart_annotations(fig_intra, idf, recent_bars=45)
        
        render_draggable_plotly_chart(fig_intra, use_container_width=True)
        render_chart_box_meaning_panel("intraday", expanded=False, technical_lines=[f"현재 분봉 가격: {fmt_price(i_last)}{unit}", f"전환선: {fmt_price(i_last_conv)}{unit}", f"Stochastic %K: {float(i_stoch_k.iloc[-1]) if len(i_stoch_k) else np.nan:.1f}"], conclusion="분봉 신호는 빠르게 바뀌므로 일봉 지지/저항과 함께 사용하세요.")
    else:
        st.info("이 종목의 실시간 분봉 데이터를 가져오지 못했습니다. 야간 세션 또는 거래소 휴장 여부를 확인하세요.")

st.caption(f"버전: {APP_VERSION} · 실행: streamlit run app_all_in_one.py · 데이터 소스: yfinance{' + FinanceDataReader' if FDR_AVAILABLE else ''} · 패치 포인트: [PATCH-FIB] / [PATCH-UI] 섹션 확인")


# ═══════════════════════════════════════════════════════════════
