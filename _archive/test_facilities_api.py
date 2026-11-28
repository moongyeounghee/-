import os
import requests
import json

def test_api():
    # 공공데이터포털 인증키: 코드에 직접 쓰지 말고 환경변수로 넘긴다.
    key = os.getenv("DATA_GO_KR_API_KEY")
    url = "http://apis.data.go.kr/B551177/FacilitiesInformation/getFacilitesInfo"
    params = {"serviceKey": key, "type": "json", "numOfRows": 5, "pageNo": 1}
    
    res = requests.get(url, params=params, timeout=10)
    if res.status_code == 200:
        data = res.json()
        with open("facilities.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("Data saved to facilities.json successfully!")
    else:
        print("Status", res.status_code, "Error:", res.text[:200])

if __name__ == "__main__":
    test_api()
