import requests
from PIL import Image
from io import BytesIO

# Download the combined image
url = "https://turing.captcha.qcloud.com/cap_union_new_getcapbysig?img_index=0&image=027905000037325400000009dcca8ce43961&sess=s0DM9g2-hFUfAarhVFISC7RwqF8lYU-7MfOb0VQ_y05mDRuKDJvtzL2V9zr-r0p3rsNkNIB8UDJH9GpodwbT6k7cPbr51G1n0jK7UUofXk6SEJqJN7YiI-9DRU18cihcthe5lcGJysg6BjvbRWspeOqUC3pzu6ZsoK9GPkUcpgyNv-uZ4DtuspSAptr1Bs9WEQjjpZnm5EG7uVEBXB9RMH6c5Iw4zs-uOh_Nco_ScukYkK8Z8AK22yj7EnxWdKsCcNlS4sQoyhGp1Y4aYLJy981Kgd_8U-dqo3ryPXjqNf0XFdp_7ccCvLFMiKjVSjs-xxlHnRSIenBUC4T67H7F0IZbK3CCgK_BKk3Kfa1DoLpOsFenZdMX2NY-lSXXJkiU73eljrsVfPjTO1AuRk8IiD8YXrTd-gaQVc"
response = requests.get(url)
combined_img = Image.open(BytesIO(response.content))

# Extract the three images
# First image position: -58.3333px -204.167px
img1 = combined_img.crop((-58, -204, -58+50, -204+50))

# Second and third image positions need to be calculated based on the first image's position
# Assuming they are arranged in a grid pattern
img2 = combined_img.crop((-58+50, -204, -58+100, -204+50))
img3 = combined_img.crop((-58+100, -204, -58+150, -204+50))

# Save the extracted images
img1.save("image1.png")
img2.save("image2.png")
img3.save("image3.png")

print("Images extracted and saved successfully!")