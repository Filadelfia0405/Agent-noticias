from googlenewsdecoder import new_decoderv1, new_decoderv2, new_decoderv3, decoderv1

url = "https://news.google.com/rss/articles/CBMijwFBVV95cUxONWJ1aW5BU2FVREJCcU9PUXFtb3BQall3LVlncm9nT1pJRnhlelpaLTVGNkRfbmpGa1dNRnlEVkdiaGJuTnhzM2p0eDlGRllMMHRFWDdKZGExeXFZamhZWW12ZXprLW9ncXRrYm02akUwcm1UbVlfV29tRzlNMWZMMk9MV3pHU2ZEWElhRGkzNA?oc=5"

try:
    res = new_decoderv1(url)
    print(f"new_decoderv1: {res}")
except Exception as e:
    print(f"new_decoderv1 failed: {e}")

try:
    res = decoderv1(url)
    print(f"decoderv1: {res}")
except Exception as e:
    print(f"decoderv1 failed: {e}")
