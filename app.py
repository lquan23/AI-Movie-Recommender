import pickle
import streamlit as st
import requests
import pandas as pd

# 1. Cấu hình giao diện trang web
st.set_page_config(page_title="AI Movie Explorer", layout="wide")

# 2. CSS tinh chỉnh
st.markdown("""
    <style>
    .main { background-color: #0e1117; }

    details > summary {
        list-style: none;
    }
    details > summary::-webkit-details-marker {
        display: none;
    }

    .movie-title {
        color: white;
        font-size: 15px;
        font-weight: bold;
        text-align: center;
        margin-bottom: 8px;
        min-height: 45px;
    }

    .info-box {
        background-color: #1a1c23;
        padding: 12px;
        border-radius: 8px;
        margin-top: 8px;
        text-align: justify;
        font-size: 13px;
        color: #e0e0e0;
        border-left: 3px solid #e50914; 
    }
    </style>
    """, unsafe_allow_html=True)


# 3. Hàm gọi API lấy ảnh Poster, Diễn viên và Tóm tắt Tiếng Việt
def fetch_movie_details(movie_id):
    try:
        # Đã đổi sang language=vi-VN
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=vi-VN&append_to_response=credits"
        data = requests.get(url).json()

        poster = "https://image.tmdb.org/t/p/w500/" + data.get('poster_path', '')

        # Lấy tóm tắt tiếng Việt từ API
        vi_overview = data.get('overview', '')

        cast = []
        if 'credits' in data and 'cast' in data['credits']:
            for i in range(min(3, len(data['credits']['cast']))):
                cast.append(data['credits']['cast'][i]['name'])

        actors = ", ".join(cast) if cast else "Đang cập nhật..."
        return poster, actors, vi_overview
    except:
        return "https://www.prokerala.com/movies/assets/img/no-poster-available.jpg", "Không có thông tin", ""


# 4. Hàm xử lý thuật toán gợi ý phim
def recommend(movie):
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])

    recommends = []
    for i in distances[1:6]:
        movie_data = movies.iloc[i[0]]

        # Hứng thêm biến vi_overview trả về
        poster_url, actor_names, vi_overview = fetch_movie_details(movie_data.movie_id)

        # LOGIC DỰ PHÒNG: Nếu không có tiếng Việt, lấy lại tiếng Anh từ file .pkl
        final_overview = vi_overview if vi_overview.strip() else getattr(movie_data, 'overview',
                                                                         'Đang cập nhật mô tả...')

        recommends.append({
            'title': movie_data.title,
            'poster': poster_url,
            'overview': final_overview,
            'year': getattr(movie_data, 'release_date', 'N/A'),
            'actors': actor_names
        })
    return recommends


# 5. Tải dữ liệu
movies_dict = pickle.load(open('movie_list.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)
similarity = pickle.load(open('similarity.pkl', 'rb'))

# 6. Xây dựng khối hiển thị
st.title('🎬 HỆ THỐNG GỢI Ý PHIM AI')

col_l, col_c, col_r = st.columns([1, 2, 1])
with col_c:
    selected_movie = st.selectbox("Chọn hoặc gõ tên một bộ phim bạn thích:", movies['title'].values)
    btn = st.button('Gợi ý phim tương tự')

# 7. Trả kết quả
if btn:
    results = recommend(selected_movie)
    cols = st.columns(5)
    for i in range(5):
        with cols[i]:
            st.markdown(f"""
<p class="movie-title">{results[i]['title']}</p>
<details>
<summary style="cursor: pointer;">
<img src="{results[i]['poster']}" style="width:100%; border-radius:8px; box-shadow: 0 4px 8px rgba(0,0,0,0.5);" title="Nhấn để xem chi tiết">
</summary>
<div class="info-box">
<p style="margin:0 0 5px 0;"><b>Năm:</b> {results[i]['year']}</p>
<p style="margin:0 0 5px 0;"><b>Diễn viên:</b> {results[i]['actors']}</p>
<p style="margin:0;"><b>Tóm tắt:</b> {results[i]['overview']}</p>
</div>
</details>
""", unsafe_allow_html=True)