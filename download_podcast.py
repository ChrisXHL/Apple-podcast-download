import requests
import re
import sys
import os
from urllib.parse import unquote

def download_podcast(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36'
    }

    print(f"正在获取页面内容: {url}...")
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"请求失败: {e}")
        return

    html_content = response.text

    # 尝试提取标题
    title_match = re.search(r'<title>(.*?)</title>', html_content)
    if title_match:
        # 清理标题，移除多余部分如 " - Apple Podcasts"
        full_title = title_match.group(1)
        clean_title = full_title.split(' - ')[0]
        # 移除文件系统非法字符
        clean_title = re.sub(r'[\\/*?:"<>|]', "", clean_title)
        filename = f"{clean_title}.mp3"
    else:
        filename = "podcast_episode.mp3"
        print("未找到标题，使用默认文件名。")

    print(f"检测到剧集标题: {filename}")

    # 尝试提取 MP3 链接
    # 匹配常见的音频链接模式
    # pattern = r'(https?://[^"\']+\.mp3)' 
    # Apple Podcasts 页面里经常出现在 JSON 数据或者直接的 asset url 中
    # 之前的 grep pattern 是 'http[^"]*\.mp3'
    mp3_match = re.search(r'(https?://[^"\'\s]+\.mp3)', html_content)
    
    if not mp3_match:
        print("在页面中未找到 MP3 链接。")
        return

    mp3_url = mp3_match.group(1)
    print(f"找到音频链接: {mp3_url}")

    print(f"开始下载: {filename}...")
    
    try:
        with requests.get(mp3_url, stream=True, headers=headers) as r:
            r.raise_for_status()
            total_length = r.headers.get('content-length')

            with open(filename, 'wb') as f:
                if total_length is None:  # no content length header
                    f.write(r.content)
                else:
                    dl = 0
                    total_length = int(total_length)
                    for data in r.iter_content(chunk_size=4096):
                        dl += len(data)
                        f.write(data)
                        done = int(50 * dl / total_length)
                        sys.stdout.write(f"\r[{'=' * done}{' ' * (50 - done)}] {dl/1024/1024:.2f} MB")
                        sys.stdout.flush()
        print(f"\n下载完成: {os.path.abspath(filename)}")
    except Exception as e:
        print(f"\n下载出错: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("使用方法: python3 download_podcast.py <URL>")
    else:
        download_podcast(sys.argv[1])
