from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver import ActionChains
import cv2
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

options = webdriver.ChromeOptions()
# options = webdriver.FirefoxOptions()

# options = webdriver.ChromeOptions()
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

#iframe = driver.find_element(By.XPATH, "//iframe[@id='tcaptcha_iframe_dy']")

iframe = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.XPATH, "//iframe[@id='tcaptcha_iframe_dy']"))
)

driver.switch_to.frame(iframe)  # 切换至验证码框架[3]()
time.sleep(3)

#slider = driver.find_element(By.CSS_SELECTOR, ".tcaptchatc-fg-item.tc-slider-normal_drag_button")  # 滑块元素
slider = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.XPATH, 
        '//div[contains(@class, "tc-fg-item") and @aria-label="拖动下方滑块完成拼图"]'))
)
    
    # element = WebDriverWait(driver, 10).until(
    #     EC.presence_of_element_located((By.XPATH, 
    #     '//div[contains(@class, "tc-fg-item") and @aria-label="拖动下方滑块完成拼图"]'))
    # )
    
#bg_image = driver.find_element(By.CSS_SELECTOR, "#slideBg").get_attribute("src")  # 背景图URL[4]()
# bg_image = WebDriverWait(driver, 10).until(
#     EC.presence_of_element_located((By.CSS_SELECTOR, "#slideBg").get_attribute("src"))
# )

# 下载并读取背景图与缺口图
# bg_img = cv2.imread('background.png', 0)  # 灰度处理
# gap_img = cv2.imread('gap.png', 0)
# 通过模板匹配计算缺口位置
# result = cv2.matchTemplate(bg_img, gap_img, cv2.TM_CCOEFF_NORMED)
# _, max_val, _, max_loc = cv2.minMaxLoc(result)
# gap_x = max_loc[0]()  # 获取缺口X坐标[2](*args
gap_x = 250  #
action = ActionChains(driver)
action.click_and_hold(slider).perform()
# 分段移动模拟真人操作（加速-减速）
action.move_by_offset(gap_x*0.3, 0).pause(0.2)
action.move_by_offset(gap_x*0.5, 0).pause(0.1)
action.move_by_offset(gap_x*0.2, 0).perform()
action.release().perform()

# actions = ActionChains(driver)
# actions.click_and_hold(slider).perform()   # 按住滑块 
# actions.move_by_offset(300,  0).perform()  # 水平移动300像素 
# actions.release().perform()   # 释放鼠标 

# 切换回主文档（重要！）
driver.switch_to.default_content()

driver.quit()
print("登录成功！")


def generate_slider_track(distance):
    """生成减速滑动轨迹"""
    track = []  # 用于存储滑动轨迹的列表
    current = 0  # 初始化滑块当前位置
    mid = distance * 4/5  # 前80%快速滑动
    t = 0.2  # 每步滑动的时间间隔
    v0 = 0  # 初始速度
    
    while current < distance:
        if current < mid:
            a = 2  # 前80%加速滑动，加速度为2
        else:  # 最后20%减速
            a = -3  # 减速度为-3
        v = v0 + a*t  # 当前速度
        move = v0*t + 0.5*a*t*t  # 当前步移动距离
        current += move  # 更新滑块当前位置
        track.append(round(move))  # 将当前步移动距离添加到轨迹列表中
        v0 = v  # 更新速度
    return track  # 返回生成的滑动轨迹

