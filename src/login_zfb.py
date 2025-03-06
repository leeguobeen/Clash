from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time  # 导入time模块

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
driver.execute_script(
    "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
)

driver.get("http://zfb.plus/index/index.php")
time.sleep(3)

# 定位元素并输入账号密码（使用显式等待）
username = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.ID, "zhanghao"))
)
password = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='password']"))
)
username.send_keys("18266800878")
password.send_keys("18266800878")

# username = WebDriverWait(driver, 10).until(
#     EC.presence_of_element_located((By.ID, "zhanghao"))
# )
# username.send_keys("18266800878")

# password = WebDriverWait(driver, 10).until(
#     EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='password']"))
# )
# password.send_keys("18266800878")

# 提交表单
driver.find_element(By.CLASS_NAME, "denglu").click()

# 方式2：等待URL变更
WebDriverWait(driver, 10).until(
    lambda d: d.current_url.startswith("http://zfb.plus/index/index.php")
)
print("登录成功！")
time.sleep(3)

xuexi = driver.find_element(By.XPATH, "//a[@lay-href='add2']")
xuexi.click()
print("进入学习页面！")

# 显式等待iframe加载
iframe = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.XPATH, "//iframe[@src='add2']"))
)
print("iframe加载成功！")

# iframe.find_element(By.CSS_SELECTOR, 'button.el-button--primary i.el-icon-search + span').click()

# 切换至iframe
driver.switch_to.frame(iframe)
time.sleep(3)

xinXiTianXie = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located(
        (
            By.XPATH,
            "//input[contains(@placeholder,'手机号') and @class='el-input__inner']",
        )
    )
)

# xinXiTianXie = driver.find_element(By.XPATH, "//input[contains(@placeholder,'手机号') and @class='el-input__inner']")
xinXiTianXie.send_keys("12345667890")
print("输入手机号码！")

# 方案2：组合class属性定位
# Wait for the overlay to disappear
# button = WebDriverWait(driver, 10).until(
#     EC.invisibility_of_element_located((By.XPATH, "//button[contains(@class,'el-button--primary') and .//span[text()='立即查询']]"))
# )
# button = driver.find_element(By.XPATH, "//button[contains(@class,'el-button--primary') and .//span[text()='立即查询']]")
time.sleep(3)
lijichaxun = WebDriverWait(driver, 10).until(
    EC.presence_of_element_located(
        (
            By.XPATH,
            "//button[contains(@class,'el-button--primary') and .//span[text()='立即查询']]",
        )
    )
)
lijichaxun.click()
print("立即查询！")

time.sleep(3)

# 切换回主文档（重要！）
driver.switch_to.default_content()
# 精确匹配文本
exit = driver.find_element(By.XPATH, "//*[text()='退出登录']")
exit.click()
print("退出登录！")

# 添加等待或暂停操作，防止浏览器自动关闭
# time.sleep(30)  # 等待30秒
# 或者使用 input() 函数等待用户输入
# input("按任意键继续...")

time.sleep(3)

driver.quit()
