from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
import time
import cv2
import numpy as np
import requests
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def download_image(url, file_name):
    """下载验证码图片"""
    if url.startswith("data:"):
        # Handle base64 encoded data URI
        import base64

        header, data = url.split(",", 1)
        image_data = base64.b64decode(data)
        with open(file_name, "wb") as f:
            f.write(image_data)
    else:
        # Handle regular HTTP URL
        import requests

        with open(file_name, "wb") as f:
            f.write(requests.get(url).content)


def extract_style_info(style_str):
    """从style字符串中提取背景位置、大小、宽度、高度和左偏移信息"""
    style_info = {
        'bg_position': [0, 0],
        'bg_size': [0, 0],
        'width': 0,
        'height': 0,
        'left': 0,
        'top': 0
    }

    # 提取背景位置
    if "background-position:" in style_str:
        pos_str = style_str.split("background-position:")[1].split(";")[0].strip()
        pos_parts = pos_str.split()
        if len(pos_parts) >= 2:
            style_info['bg_position'][0] = float(pos_parts[0].replace("px", ""))
            style_info['bg_position'][1] = float(pos_parts[1].replace("px", ""))

    # 提取背景大小
    if "background-size:" in style_str:
        size_str = style_str.split("background-size:")[1].split(";")[0].strip()
        size_parts = size_str.split()
        if len(size_parts) >= 2:
            style_info['bg_size'][0] = float(size_parts[0].replace("px", ""))
            style_info['bg_size'][1] = float(size_parts[1].replace("px", ""))

    # 提取宽度
    if "width:" in style_str:
        width_str = style_str.split("width:")[1].split(";")[0].strip()
        style_info['width'] = float(width_str.replace("px", ""))

    # 提取高度
    if "height:" in style_str:
        height_str = style_str.split("height:")[1].split(";")[0].strip()
        style_info['height'] = float(height_str.replace("px", ""))

    # 提取左偏移
    if "left:" in style_str:
        left_str = style_str.split("left:")[1].split(";")[0].strip()
        style_info['left'] = float(left_str.replace("px", ""))

    # 提取顶部偏移
    if "top:" in style_str:
        top_str = style_str.split("top:")[1].split(";")[0].strip()
        style_info['top'] = float(top_str.replace("px", ""))

    return style_info


def process_slide_image(slide_path, bg_path, style_info):
    """根据样式信息处理滑块图片"""
    from PIL import Image

    # 读取原始图片
    slide_img = Image.open(slide_path)

    # 计算滑块在原始图像中的位置
    x_offset = abs(style_info['bg_position'][0])
    y_offset = abs(style_info['bg_position'][1])

    # 调整滑块图像大小（如果需要）
    if style_info['bg_size'][0] > 0 and style_info['bg_size'][1] > 0:
        slide_img = slide_img.resize((int(style_info['bg_size'][0]), int(style_info['bg_size'][1])))

    # 从滑块图像中裁剪出实际需要的部分
    crop_width = int(style_info['width'])
    crop_height = int(style_info['height'])

    # 确保裁剪区域不超出图像边界
    if x_offset + crop_width <= slide_img.width and y_offset + crop_height <= slide_img.height:
        # 直接裁剪并保存滑块图片，保持原始大小
        cropped_slide = slide_img.crop((x_offset, y_offset, x_offset + crop_width, y_offset + crop_height))
        cropped_slide.save(slide_path)
        print(f"已裁剪滑块图片，原始位置: ({x_offset}, {y_offset}), 大小: {crop_width}x{crop_height}")

        # 返回滑块在背景图中的位置信息
        return {
            'position': (style_info['left'], style_info['top']),
            'size': (crop_width, crop_height),
            'bg_position': style_info['bg_position']
        }
    else:
        print(f"警告: 裁剪区域超出图像边界 - 图像大小: {slide_img.width}x{slide_img.height}, 裁剪区域: ({x_offset}, {y_offset}, {x_offset + crop_width}, {y_offset + crop_height})")
        # 保存原始图像以便调试
        slide_img.save(slide_path)
        return None
def get_distance(gap_path, slide_path, slide_info=None):
    """计算滑块需要移动的距离"""
    import cv2
    import numpy as np

    # 读取背景图和滑块图
    bg_img = cv2.imread(gap_path)
    slide_img = cv2.imread(slide_path)

    if bg_img is None or slide_img is None:
        print("错误：无法读取图片")
        return 0

    print(f"背景图尺寸: {bg_img.shape}")
    print(f"滑块图尺寸: {slide_img.shape}")

    # 如果有滑块位置信息，直接使用
    if slide_info and 'position' in slide_info:
        left_pos = int(slide_info['position'][0])
        print(f"使用样式信息中的滑块位置: {left_pos}")
        # return left_pos

    # 转换为灰度图
    bg_gray = cv2.cvtColor(bg_img, cv2.COLOR_BGR2GRAY)
    slide_gray = cv2.cvtColor(slide_img, cv2.COLOR_BGR2GRAY)

    # 对滑块图像进行边缘检测，以便更好地识别滑块
    slide_edges = cv2.Canny(slide_gray, 100, 200)

    # 使用模板匹配查找滑块在背景图中的位置
    result = cv2.matchTemplate(bg_gray, slide_gray, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

    print(f"匹配结果: min_val={min_val}, max_val={max_val}")
    print(f"最佳匹配位置: {max_loc}")

    # 返回滑块需要移动的距离
    distance = max_loc[0]-left_pos
    print(f"计算距离: {distance}")

    # 可视化匹配结果（调试用）
    top_left = max_loc
    bottom_right = (top_left[0] + slide_img.shape[1], top_left[1] + slide_img.shape[0])
    cv2.rectangle(bg_img, top_left, bottom_right, (0, 255, 0), 2)
    cv2.imwrite('debug_match.png', bg_img)
    return distance


def generate_tracks(distance):
    """生成滑动轨迹"""
    tracks = []
    current = 0
    mid = distance * 3 / 4
    t = 0.2
    v = 0
    while current < distance:
        if current < mid:
            a = 2
        else:
            a = -3
        v0 = v
        v = v0 + a * t
        move = v0 * t + 0.5 * a * t * t
        current += move
        tracks.append(round(move))
    return tracks


def slide_verify(driver, slider, distance):
    """模拟拖动滑块"""
    # 获取滑块容器的宽度
    try:
        container = driver.find_element(By.CSS_SELECTOR, ".tc-drag-track")
    except:
        # 如果找不到.tc-drag-track，尝试更通用的选择器
        container = driver.find_element(By.CSS_SELECTOR, ".tc-drag")
    container_width = container.size["width"]

    # 确保距离不超过容器宽度
    if distance > container_width:
        print(f"调整距离: {distance} -> {container_width}")
        distance = container_width

    ActionChains(driver).click_and_hold(slider).perform()
    for track in generate_tracks(distance):
        ActionChains(driver).move_by_offset(track, 0).perform()
    time.sleep(0.5)
    ActionChains(driver).release().perform()


def get_bg_url(element):
    """从元素中提取背景图片 URL"""
    style = element.get_attribute("style")
    bg_url = style.split("url(")[1].split(")")[0].strip('"')
    return bg_url


def main():
    options = webdriver.ChromeOptions()
    # 移除自动化控制标志
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_argument("--disable-dev-shm-usage")
    # options.add_argument("--headless=new")   # 新版Chrome推荐写法
    driver = webdriver.Chrome(options=options)
    # 设置浏览器缩放为100%
    driver.execute_script("document.body.style.zoom='100%'")
    # 覆盖navigator.webdriver 属性
    driver.execute_script(
        "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    )

    driver.get("https://auth.smartedu.cn/uias/login")

    # 通过ID定位用户名输入框元素
    username = driver.find_element(By.ID, "username")
    # 通过ID定位密码输入框元素
    password = driver.find_element(By.ID, "tmpPassword")
    # 向用户名输入框发送登录账号
    username.send_keys("15869949806")
    # 向密码输入框发送登录密码
    password.send_keys("Aqwerasdf1")

    # 直接勾选
    driver.find_element(By.ID, "agreementCheckbox").click()

    # 提交表单
    driver.find_element(By.ID, "loginBtn").click()

    # 等待 iframe 加载并切换
    iframe = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//iframe[@id='tcaptcha_iframe_dy']"))
    )

    driver.switch_to.frame(iframe)  # 切换至验证码框架
    time.sleep(3)

    # 找到背景图片元素
    bg_element = driver.find_element(By.ID, "slideBg")
    bg_url = get_bg_url(bg_element)

    # 找到滑块图片元素
    # 找到滑块图片元素
    try:
        elements = driver.find_elements(By.CLASS_NAME, "tc-fg-item")  # 获取所有匹配的元素

        # 查找宽高为50px的元素
        target_element = None
        for element in elements:
            style = element.get_attribute("style")
            style_info = extract_style_info(style)

            # 打印每个元素的宽高信息，用于调试
            print(f"Element width: {style_info['width']}, height: {style_info['height']}")

            # 检查是否是宽高为50px的元素
            if style_info['width'] == 50.0 and style_info['height'] == 50.0:
                target_element = element
                print("找到宽高为50px的滑块元素")
                break

        # 如果没有找到宽高为50px的元素，则使用第一个元素
        if target_element is None:
            print("未找到宽高为50px的元素，使用第一个元素")
            if elements:
                target_element = elements[0]
            else:
                raise Exception("未找到任何滑块元素")

        # 打印找到的元素的HTML 
        outer_html = target_element.get_attribute('outerHTML')
        print(outer_html)

        # 获取元素的样式信息
        style = target_element.get_attribute("style")
        print(f"slide style: {style}")

        # 提取样式信息
        style_info = extract_style_info(style)
        print(f"样式信息: {style_info}")

        # 尝试获取src属性
        slide_url = target_element.get_attribute("src")

        # 如果没有src属性，从style中提取背景图片URL
        if not slide_url:
            if "background-image:" in style:
                slide_url = style.split("url(")[1].split(")")[0].strip('"')
            else:
                raise Exception("无法从style中提取背景图片URL")

        if not slide_url:
            raise Exception("无法获取滑块图片URL")

    except Exception as e:
        print(f"获取滑块图片失败: {str(e)}")
        raise

    download_image(bg_url, "bg.png")
    download_image(slide_url, "slide.png")

    # 处理滑块图片
    slide_info = None
    if style_info:
        slide_info = process_slide_image("slide.png", "bg.png", style_info)

    # 计算滑块需要移动的距离
    distance = get_distance("bg.png", "slide.png", slide_info)

    # 找到滑块元素
    slider = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located(
            (
                By.XPATH,
                '//div[contains(@class, "tc-slider-normal")]',
            )
        )
    )

    # 拖动滑块
    slide_verify(driver, slider, distance)

    # 等待验证完成
    time.sleep(3)
    print("验证码处理完成")

    # 切换回主文档（重要！）
    driver.switch_to.default_content()
    # 关闭浏览器
    driver.quit()


if __name__ == "__main__":
    main()
