import streamlit as st
import requests
from datetime import datetime, timedelta

# YouTube API Key
API_KEY = "AIzaSyB8nXppvUnk5a2wOq9IejorfLgHpD8KHyM"
YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
YOUTUBE_VIDEO_URL = "https://www.googleapis.com/youtube/v3/videos"
YOUTUBE_CHANNEL_URL = "https://www.googleapis.com/youtube/v3/channels"

# Streamlit App Title
st.title("YouTube Bedtime Stories Finder")

# Input Fields
days = st.number_input("Enter Days to Search (1-30):", min_value=1, max_value=30, value=5)

# Choose search type
search_type = st.selectbox("Search for:", ["Videos", "Channels"])

# Keywords specific to bedtime stories (general, not just warriors)
keywords = [
    "Bedtime Stories",
    "Bedtime Story for Adults",
    "Bedtime Story for Sleep",
    "Relaxing Bedtime Story",
    "Sleep Story",
    "Calm Bedtime Narration",
    "Fantasy Bedtime Story",
    "Children Bedtime Story",
    "Fairy Tale Bedtime Story",
    "Bedtime Story to Relax"
]

# Fetch Data Button
if st.button("Find Results"):
    try:
        start_date = (datetime.utcnow() - timedelta(days=int(days))).isoformat("T") + "Z"
        all_results = []

        for keyword in keywords:
            st.write(f"Searching for keyword: {keyword}")

            if search_type == "Videos":
                # --- VIDEO SEARCH ---
                search_params = {
                    "part": "snippet",
                    "q": keyword,
                    "type": "video",
                    "order": "viewCount",
                    "publishedAfter": start_date,
                    "maxResults": 10,
                    "key": API_KEY,
                }
                response = requests.get(YOUTUBE_SEARCH_URL, params=search_params)
                data = response.json()

                if "items" not in data or not data["items"]:
                    continue

                videos = data["items"]
                video_ids = [v["id"]["videoId"] for v in videos if "id" in v and "videoId" in v["id"]]
                channel_ids = [v["snippet"]["channelId"] for v in videos if "snippet" in v and "channelId" in v["snippet"]]

                if not video_ids:
                    continue

                # Fetch video statistics
                stats_params = {"part": "statistics", "id": ",".join(video_ids), "key": API_KEY}
                stats_response = requests.get(YOUTUBE_VIDEO_URL, params=stats_params)
                stats_data = stats_response.json()

                # Fetch channel statistics
                channel_params = {"part": "snippet,statistics", "id": ",".join(channel_ids), "key": API_KEY}
                channel_response = requests.get(YOUTUBE_CHANNEL_URL, params=channel_params)
                channel_data = channel_response.json()

                for v, stat, channel in zip(videos, stats_data.get("items", []), channel_data.get("items", [])):
                    title = v["snippet"].get("title", "N/A")
                    description = v["snippet"].get("description", "")[:200]
                    video_url = f"https://www.youtube.com/watch?v={v['id']['videoId']}"
                    views = int(stat["statistics"].get("viewCount", 0))
                    subs = int(channel["statistics"].get("subscriberCount", 0))

                    if subs < 3000:  # Filter small channels
                        all_results.append({
                            "Title": title,
                            "Description": description,
                            "URL": video_url,
                            "Views": views,
                            "Subscribers": subs
                        })

            elif search_type == "Channels":
                # --- CHANNEL SEARCH ---
                search_params = {
                    "part": "snippet",
                    "q": keyword,
                    "type": "channel",
                    "order": "viewCount",
                    "publishedAfter": start_date,
                    "maxResults": 5,
                    "key": API_KEY,
                }
                response = requests.get(YOUTUBE_SEARCH_URL, params=search_params)
                data = response.json()

                if "items" not in data or not data["items"]:
                    continue

                channel_ids = [c["snippet"]["channelId"] for c in data["items"]]

                # Fetch channel statistics
                channel_params = {"part": "snippet,statistics", "id": ",".join(channel_ids), "key": API_KEY}
                channel_response = requests.get(YOUTUBE_CHANNEL_URL, params=channel_params)
                channel_data = channel_response.json()

                for channel in channel_data.get("items", []):
                    title = channel["snippet"].get("title", "N/A")
                    description = channel["snippet"].get("description", "")[:200]
                    channel_url = f"https://www.youtube.com/channel/{channel['id']}"
                    subs = int(channel["statistics"].get("subscriberCount", 0))

                    if subs < 3000:  # Filter small channels
                        all_results.append({
                            "Title": title,
                            "Description": description,
                            "URL": channel_url,
                            "Subscribers": subs
                        })

        # Display results
        if all_results:
            st.success(f"Found {len(all_results)} results across all keywords!")
            for result in all_results:
                st.markdown(
                    f"**Title:** {result['Title']}  \n"
                    f"**Description:** {result['Description']}  \n"
                    f"**URL:** [Visit]({result['URL']})  \n"
                    f"**Views:** {result.get('Views', 'N/A')}  \n"
                    f"**Subscribers:** {result['Subscribers']}"
                )
                st.write("---")
        else:
            st.warning("No results found for channels/videos with fewer than 3,000 subscribers.")

    except Exception as e:
        st.error(f"An error occurred: {e}")
