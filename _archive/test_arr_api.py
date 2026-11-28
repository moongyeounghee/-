import os
import requests

# 공공데이터포털 인증키: 코드에 직접 쓰지 말고 환경변수로 넘긴다.
API_KEY = os.getenv("DATA_GO_KR_API_KEY")

def test_api(url):
    params = {
        "serviceKey": API_KEY,
        "type": "json",
        "pageNo": "1",
        "numOfRows": "100"
    }
    print(f"Testing {url}")
    try:
        response = requests.get(url, params=params, timeout=10)
        print("Status Code:", response.status_code)
        if response.status_code == 200:
            try:
                print("Response:", response.json())
            except:
                print("Raw text:", response.text[:500])
        else:
            print("Raw text:", response.text[:500])
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    test_api("http://apis.data.go.kr/B551177/StatusOfArrivalsAPI/getArrivalsList")
    test_api("http://apis.data.go.kr/B551177/StatusOfArrivals/getArrivalsCongestion")
