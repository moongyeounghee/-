import os
import sys
import io
import requests
import pandas as pd
from datetime import datetime

# 공공데이터포털 인증키는 코드에 직접 쓰지 않는다.
#   DATA_GO_KR_API_KEY=...  (.env·환경변수, 배포 시 Streamlit secrets)
def _get_data_go_kr_key():
    """인증키는 환경변수에서 먼저 읽고, 없으면 Streamlit secrets에서 읽는다."""
    key = os.getenv("DATA_GO_KR_API_KEY")
    if key:
        return key
    try:
        import streamlit as st
        return st.secrets.get("DATA_GO_KR_API_KEY")
    except Exception:
        return None


API_KEY = _get_data_go_kr_key()
URL = "https://apis.data.go.kr/B551177/statusOfAllFltDeOdp/getFltDeparturesDeOdp"

def format_time(time_str):
    """ '202603240005' 형식을 '00:05' 형식으로 변환 """
    if not time_str or len(time_str) < 12:
        return "N/A"
    return f"{time_str[8:10]}:{time_str[10:12]}"

def get_departure_flights():
    """
    공공데이터포털의 출국(출발) 여객기 운항정보 API를 호출하여 DataFrame 형태로 반환합니다.
    """
    today_str = datetime.now().strftime("%Y%m%d")
    
    params = {
        "serviceKey": API_KEY,
        "pageNo": "1",
        "numOfRows": "1000",
        "searchDate": today_str,
        "searchFrom": "0000",
        "searchTo": "2400",
        "passengerOrCargo": "P",  # 여객기만 (대문자 P 기준)
        "type": "json"            # JSON 응답 포맷
    }
    
    try:
        response = requests.get(URL, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        # 에러 체크
        header = data.get("response", {}).get("header", {})
        if header.get("resultCode") != "00":
            print(f"API 에러: {header.get('resultMsg', 'Unknown')}")
            return None
            
        items = data.get("response", {}).get("body", {}).get("items", [])
        if not items:
            print("조회된 출국/출발 운항 정보가 없습니다.")
            return None
            
        parsed_data = []
        for v in items:
            flight_id = v.get("flightId", "")
            airline = v.get("airline", "")
            airport = v.get("airport", "")
            
            sch_time = format_time(v.get("scheduleDatetime"))
            est_time = format_time(v.get("estimatedDatetime"))
            
            chkin_range = v.get("chkinRange", "미정")
            gate_no = v.get("gateNumber", "미정")
            terminal = v.get("terminalId", "N/A")
            remark = v.get("remark", "")
            
            parsed_data.append({
                "편명": flight_id,
                "항공사": airline,
                "목적지": airport,
                "예정시간": sch_time,
                "변경/출발시간": est_time,
                "체크인카운터": chkin_range,
                "탑승구(Gate)": gate_no,
                "터미널": terminal,
                "상태": remark
            })
            
        return pd.DataFrame(parsed_data)
        
    except requests.exceptions.RequestException as e:
        print(f"API 통신 실패 (네트워크 에러): {e}")
        return None
    except ValueError:
        print("JSON 데이터를 파싱하는데 실패했습니다.")
        return None

if __name__ == "__main__":
    # 윈도우 터미널 인코딩(이모지 등) 에러 방지
    sys.stdout = io.TextIOWrapper(sys.stdout.detach(), encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.detach(), encoding='utf-8')

    print("🛫 실시간 인천공항 출국(출발) 여객기 정보 조회 중...\n")
    df_departures = get_departure_flights()
    
    if df_departures is not None and not df_departures.empty:
        # 1. 현재 시간 가져오기 (비교를 위해 HH:MM 포맷)
        current_time_hm = datetime.now().strftime("%H:%M")
        print(f"⏰ [현재 시간 기준]: {current_time_hm} 이후 출발 스케줄\n")
        
        # 2. 현재 시간 이후의 항공편만 필터링
        df_valid = df_departures[df_departures["예정시간"] != "N/A"]
        df_filtered = df_valid[df_valid["예정시간"] >= current_time_hm].copy()
        
        if df_filtered.empty:
            print("⚠️ 현재 시간 이후의 데이터가 없어, 조회된 데이터 중 가장 마지막(가장 늦은 시간) 10개 스케줄을 보여드립니다.\n")
            df_sorted = df_valid.sort_values(by="예정시간", ascending=True).reset_index(drop=True)
            print(df_sorted.tail(10).to_string())
        else:
            # 시간순 정렬 (현재 시간 기준 임박한 비행기부터 반환)
            df_sorted = df_filtered.sort_values(by="예정시간", ascending=True).reset_index(drop=True)
            
            # 상위 20개만 간략 출력
            print(df_sorted.head(20).to_string())
            
        print("\n💡 [출국 현황 요약 (전체 데이터 기준)]")
        total = len(df_valid)
        delayed = df_valid[df_valid['상태'].str.contains('지연', na=False)]
        departed = df_valid[df_valid['상태'].str.contains('출발', na=False)]
        print(f"👉 전체 조회된 여객기 수: {total} 편")
        print(f"👉 '출발 완료' 처리된 여객기: {len(departed)} 편")
        print(f"👉 '지연' 상태인 여객기: {len(delayed)} 편")
    else:
        print("출국 정보를 불러오지 못했습니다.")
