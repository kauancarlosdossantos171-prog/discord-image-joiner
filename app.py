
from flask import Flask, request, Response
from PIL import Image
from io import BytesIO
from urllib.parse import urlparse
import requests

app = Flask(__name__)

ALLOWED_HOSTS = {
    "cdn.discordapp.com",
    "media.discordapp.net",
    "images.unsplash.com"
}

def download_image(url):
    parsed = urlparse(url)

    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError("Link de imagem não permitido")

    response = requests.get(
        url,
        timeout=15,
        stream=True,
        allow_redirects=False
    )

    if response.status_code != 200:
        raise ValueError("Não foi possível baixar a imagem")

    if not response.headers.get("Content-Type", "").startswith("image/"):
        raise ValueError("O link não contém uma imagem")

    data = response.raw.read(8 * 1024 * 1024 + 1)

    if len(data) > 8 * 1024 * 1024:
        raise ValueError("Imagem muito grande")

    image = Image.open(BytesIO(data))
    image.load()
    return image.convert("RGB")


@app.route("/")
def home():
    return "Montador de imagens online!"


@app.route("/join")
def join():
    try:
        url1 = request.args.get("image1")
        url2 = request.args.get("image2")

        if not url1 or not url2:
            return "Envie duas imagens", 400

        img1 = download_image(url1)
        img2 = download_image(url2)

        img1.thumbnail((700, 500))
        img2.thumbnail((700, 500))

        height = max(img1.height, img2.height)
        divider = 8

        result = Image.new(
            "RGB",
            (img1.width + divider + img2.width, height),
            "white"
        )

        result.paste(img1, (0, (height - img1.height) // 2))
        result.paste(img2, (img1.width + divider, (height - img2.height) // 2))

        output = BytesIO()
        result.save(output, format="PNG")
        output.seek(0)

        return Response(
            output.getvalue(),
            mimetype="image/png"
        )

    except Exception as error:
        return str(error), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
      
