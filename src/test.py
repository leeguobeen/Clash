from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
import time
import cv2
import numpy as np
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

def get_distance(bg_path, slide_path):
    """计算滑块需要移动的距离"""
    # 读取背景图和滑块图
    bg = cv2.imread(bg_path, 0)
    slide = cv2.imread(slide_path, 0)
    
    print(f"背景图尺寸: {bg.shape}")
    print(f"滑块图尺寸: {slide.shape}")

    # 确保滑块图尺寸小于背景图
    if slide.shape[0] > bg.shape[0] or slide.shape[1] > bg.shape[1]:
        raise ValueError("滑块图尺寸大于背景图")
    
    # 计算搜索区域宽度
    search_width = bg.shape[1] - slide.shape[1]
    
    # 在有效区域内进行模板匹配
    bg_roi = bg[:, :search_width]
    result = cv2.matchTemplate(bg_roi, slide, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
    
    print(f"匹配结果: min_val={min_val}, max_val={max_val}")
    print(f"最佳匹配位置: {max_loc}")

    # 返回滑块距离
    distance = max_loc[0]
    print(f"计算距离: {distance}")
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
    container_width = container.size['width']
    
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
    # firefox_options.add_argument("-headless")   # 旧版写法仍有效
    driver = webdriver.Chrome(options=options)
    # driver = webdriver.Firefox(options=options)
    # 覆盖navigator.webdriver 属性
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    # options.add_experimental_option("detach", True)  # 关键参数
    driver = webdriver.Chrome(options=options)

    driver.get("https://auth.smartedu.cn/uias/login")

    # 定位元素并输入账号密码
    username = driver.find_element(By.ID, "username")
    password = driver.find_element(By.ID, "tmpPassword")
    username.send_keys("15869949806")
    password.send_keys("Aqwerasdf1")

    # 直接勾选
    driver.find_element(By.ID, "agreementCheckbox").click()

    # 提交表单
    driver.find_element(By.ID, "loginBtn").click()

    iframe = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//iframe[@id='tcaptcha_iframe_dy']"))
    )

    driver.switch_to.frame(iframe)  # 切换至验证码框架[3]()
    time.sleep(3)

    # 获取背景图和滑块图
    # bg_url = driver.find_element(By.ID, "slideBg").value_of_css_property("background-image").split('"')[1]
    # 找到背景图片元素
    bg_element = driver.find_element(By.ID, "slideBg")
    bg_url = get_bg_url(bg_element)
    
    # slide_url = driver.find_element(By.CSS_SELECTOR, "div.slider img").get_attribute("src")
    # 找到滑块图片元素
    try:
        slide_element = driver.find_element(By.CSS_SELECTOR, ".tc-fg-item img")
        slide_url = slide_element.get_attribute("src")
        
        if not slide_url:
            # 如果直接获取src失败，尝试从style中提取
            style = slide_element.get_attribute("style")
            slide_url = style.split("url(")[1].split(")")[0].strip('"')
            
        if not slide_url:
            raise Exception("无法获取滑块图片URL")
            
    except Exception as e:
        print(f"获取滑块图片失败: {str(e)}")
        raise

    download_image(bg_url, "bg.png")
    download_image(slide_url, "slide.png")

    # 计算滑块需要移动的距离
    distance = get_distance("bg.png", "slide.png")

    # 找到滑块元素
    slider = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, 
         '//div[contains(@class, "tc-fg-item") and @aria-label="拖动下方滑块完成拼图"]'))
    )

    # 拖动滑块
    slide_verify(driver, slider, distance)

    # 等待验证完成
    time.sleep(3)
    print("验证码处理完成")

    # 关闭浏览器
    driver.quit()

if __name__ == "__main__":
    main()
