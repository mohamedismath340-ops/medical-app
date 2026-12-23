import streamlit as st
import requests

# Page Config
st.set_page_config(page_title="Cricket Live Score", page_icon="🏏", layout="wide")

st.title("🏏 Cricket Live Score (Highlightly API)")

# உங்களோட Highlightly API Key
API_KEY = "b6db612e-ef57-43e1-9d96-54fa94412f81"

# Highlightly Cricket API Endpoint
URL = "https://cricket.highlightly.net/matches"

# Headers (Highlightly நேரடியாகப் பயன்படுத்தும்போது x-rapidapi-key அல்லது x-api-key)
HEADERS = {
    "x-api-key": API_KEY,
    "x-rapidapi-key": API_KEY,
    "Accept": "application/json"
}

@st.cache_data(ttl=60)
def fetch_matches():
    try:
        response = requests.get(URL, headers=HEADERS, timeout=15)
        if response.status_code == 200:
            return response.json(), None
        else:
            return None, f"Error {response.status_code}: {response.text}"
    except Exception as e:
        return None, str(e)

if st.button("🔄 Refresh Scores"):
    st.cache_data.clear()

data, error = fetch_matches()

if error:
    st.error("API இணைப்பில் சிக்கல் உள்ளது:")
    st.code(error)
    st.info("டிப்ஸ்: மேலே வரும் எரர் மெசேஜை பார்த்து URL அல்லது Header-ஐ மாற்றுவோம்.")
elif data:
    # டேட்டா அமைப்பு list ஆக இருந்தால் அல்லது 'data' கீக்குள் இருந்தால் எடுப்பது
    matches = data.get("data", data) if isinstance(data, dict) else data
    
    if not matches or not isinstance(matches, list):
        st.warning("தற்போது எந்த மேட்ச் டேட்டாவும் கிடைக்கவில்லை.")
        with st.expander("Raw API Response (பாருங்கள்)"):
            st.json(data)
    else:
        st.success(f"மொத்தம் {len(matches)} மேட்ச்கள் கிடைத்துள்ளன!")
        cols = st.columns(2)
        for idx, match in enumerate(matches[:20]):  # முதல் 20 மேட்ச்களை மட்டும் காட்ட
            with cols[idx % 2]:
                with st.container(border=True):
                    #
