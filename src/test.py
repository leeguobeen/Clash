from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
import time
import cv2
import numpy as np
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from PIL import Image
import io


def download_image(url, file_name):
    """下载验证码图片"""
    import requests
    import base64

    # 检查是否是base64编码的图片
    if url.startswith('data:image'):
        # 处理base64编码的图片
        try:
            # 提取base64编码部分
            base64_data = url.split(',')[1]
            # 解码base64数据
            image_data = base64.b64decode(base64_data)
            # 保存图片
            with open(file_name, "wb") as f:
                f.write(image_data)
            print(f"已保存base64图片到 {file_name}")
        except Exception as e:
            print(f"处理base64图片时出错: {e}")
    else:
        # 处理常规URL
        try:
            with open(file_name, "wb") as f:
                f.write(requests.get(url).content)
            print(f"已下载图片到 {file_name}")
        except Exception as e:
            print(f"下载图片时出错: {e}")


def get_distance(bg_path, slide_path):
    """计算滑块需要移动的距离"""
    # 读取背景图和滑块图
    bg = cv2.imread(bg_path)
    slide = cv2.imread(slide_path)

    # 检查图片是否成功加载
    if bg is None or slide is None:
        print("警告: 无法加载图片，请检查文件路径")
        return None

    # 打印图片尺寸信息（调试用）
    print(f"背景图尺寸: {bg.shape}")
    print(f"滑块图尺寸: {slide.shape}")
    # 转换为灰度图
    bg_gray = cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY)

    # 对背景图进行边缘检测
    bg_edges = cv2.Canny(bg_gray, 100, 200)

    # 保存边缘检测结果（调试用）
    cv2.imwrite('bg_edges.png', bg_edges)

    # 查找背景图中的缺口位置
    height, width = bg_edges.shape

    # 定义扫描区域（通常缺口在图片的中间区域）
    scan_start_x = width // 5  # 从图片宽度的1/5处开始扫描

    # 在扫描区域内寻找边缘密度变化明显的列
    edge_density = []

    # 计算每列的边缘点密度
    for x in range(scan_start_x, width - 20):
        # 计算当前列中边缘点的数量
        edge_count = np.sum(bg_edges[:, x])
        edge_density.append(edge_count)

    # 计算边缘密度的变化率
    density_diff = np.diff(edge_density)

    # 找出变化率最大的位置
    max_diff_idx = np.argmax(density_diff)
    gap_position = scan_start_x + max_diff_idx

    # 在原图上标记检测到的缺口位置（调试用）
    marked_img = bg.copy()
    cv2.line(marked_img, (gap_position, 0), (gap_position, height), (0, 0, 255), 2)
    cv2.imwrite('marked_img.png', marked_img)

    # 返回计算出的距离
    return gap_position


def generate_slider_track(distance):
    """生成减速滑动轨迹"""
    if distance is None or not isinstance(distance, (int, float)) or distance <= 0:
        print("错误：无效的滑动距离")
        return []

    track = []  # 用于存储滑动轨迹的列表
    current = 0  # 初始化滑块当前位置
    mid = distance * 4 / 5  # 前80%快速滑动
    t = 0.2  # 每步滑动的时间间隔
    v0 = 0  # 初始速度
    while current < distance:
        if current < mid:
            a = 2  # 前80%加速滑动，加速度为2
        else:  # 最后20%减速
            a = -3  # 减速度为-3
        v = v0 + a * t  # 当前速度
        move = v0 * t + 0.5 * a * t * t  # 当前步移动距离
        current += move  # 更新滑块当前位置
        track.append(round(move))  # 将当前步移动距离添加到轨迹列表中
        v0 = v  # 更新速度
    return track  # 返回生成的滑动轨迹


def slide_verify(driver, slider, distance):
    """模拟拖动滑块"""
    # 添加一些随机性，使滑动更像人类
    ActionChains(driver).click_and_hold(slider).perform()
    time.sleep(0.1)  # 短暂停顿，模拟人类行为

    # 使用改进的轨迹生成函数
    tracks = generate_slider_track(distance)

    if not tracks:
        print("无法生成有效的滑动轨迹")
        ActionChains(driver).release().perform()
        return
    # 执行滑动
    for track in tracks:
        ActionChains(driver).move_by_offset(track, 0).perform()
        # 添加微小的随机延迟，模拟人类操作
        time.sleep(0.01)

    # 微调，有时候会有1-2像素的误差
    ActionChains(driver).move_by_offset(-2, 0).perform()
    time.sleep(0.2)
    ActionChains(driver).move_by_offset(2, 0).perform()

    # 松开鼠标
    time.sleep(0.5)
    ActionChains(driver).release().perform()


def get_bg_url(element):
    """从元素中提取背景图片 URL"""
    style = element.get_attribute("style")
    bg_url = style.split("url(")[1].split(")")[0].strip('"')
    return bg_url


def get_slider_image(driver, slide_element):
    """获取滑块图片通过截图"""
    try:
        # 获取滑块元素的位置和大小
        location = slide_element.location
        size = slide_element.size

        print(f"滑块元素位置: {location}, 大小: {size}")

        # 截取整个页面的截图
        driver.save_screenshot("full_screenshot.png")

        # 打开截图
        full_img = Image.open("full_screenshot.png")

        # 计算滑块在截图中的坐标
        left = location['x']
        top = location['y']
        right = location['x'] + size['width']
        bottom = location['y'] + size['height']

        # 裁剪滑块图片
        slider_img = full_img.crop((left, top, right, bottom))
        slider_img.save("slide.png")

        print(f"已截取滑块图片并保存为 slide.png")
        return "slide.png"
    except Exception as e:
        print(f"截取滑块图片时出错: {e}")

        # 尝试使用JavaScript获取滑块图片
        try:
            # 使用JavaScript获取滑块元素的背景图片
            js_script = """
            var element = arguments[0];
            var style = window.getComputedStyle(element);
            return style.backgroundImage;
            """
            bg_image = driver.execute_script(js_script, slide_element)

            if bg_image and bg_image != "none":
                # 提取URL
                bg_url = bg_image.split('url("')[1].split('")')[0]
                print(f"通过JS获取到滑块图片URL: {bg_url}")

                # 下载滑块图片
                download_image(bg_url, "slide.png")
                return "slide.png"
            else:
                print("通过JS未获取到滑块背景图片")
        except Exception as js_error:
            print(f"使用JavaScript获取滑块图片时出错: {js_error}")

        # 尝试查找滑块内部的img元素
        try:
            img_element = slide_element.find_element(By.TAG_NAME, "img")
            if img_element:
                img_src = img_element.get_attribute("src")
                if img_src:
                    print(f"找到滑块内部的img元素，src: {img_src}")
                    download_image(img_src, "slide.png")
                    return "slide.png"
        except Exception as img_error:
            print(f"查找滑块内部img元素时出错: {img_error}")

        return None


def main():
    options = webdriver.ChromeOptions()
    # 移除自动化控制标志
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_argument("--disable-dev-shm-usage")
    # options.add_argument("--headless=new")   # 新版Chrome推荐写法
    # firefox_options.add_argument("-headless")   # 旧版写法仍有效
    driver = webdriver.Chrome(options=options)
    # 覆盖navigator.webdriver 属性
    driver.execute_script(
        "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    )

    try:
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

        driver.switch_to.frame(iframe)  # 切换至验证码框架
        time.sleep(3)

        # 获取背景图
        bg_element = driver.find_element(By.ID, "slideBg")
        bg_url = get_bg_url(bg_element)

        print("下载背景图片...")
        download_image(bg_url, "bg.png")

        # 尝试多种方式获取滑块元素
        print("获取滑块图片...")
        slide_element = None

        # 尝试不同的选择器
        selectors = [
            "div.tc-fg-item",
            "div.tc-slider-normal",
            "div.tc-drag-thumb",
            "div.slide-block",
            "div[aria-label='拖动下方滑块完成拼图']"
        ]

        for selector in selectors:
            try:
                slide_element = driver.find_element(By.CSS_SELECTOR, selector)
                print(f"成功找到滑块元素，使用选择器: {selector}")
                break
            except:
                continue

        if slide_element is None:
            print("无法找到滑块元素，尝试使用XPath")
            try:
                slide_element = driver.find_element(
                    By.XPATH, 
                    '//div[contains(@class, "tc-fg-item") and @aria-label="拖动下方滑块完成拼图"]'
                )
                print("成功使用XPath找到滑块元素")
            except:
                print("无法找到滑块元素")
                return
        # 获取滑块图片
        slide_path = get_slider_image(driver, slide_element)

        if slide_path is None:
            print("获取滑块图片失败")
            # 保存页面源码以便调试
            with open("page_source.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            print("已保存页面源码到 page_source.html")
            return

        # 计算滑块需要移动的距离
        print("计算滑块移动距离...")
        distance = get_distance("bg.png", slide_path)

        if distance is None:
            print("未能正确检测到滑块位置")
            return

        print(f"计算得到的滑动距离: {distance}像素")

        # 找到可拖动的滑块元素
        slider = None
        slider_selectors = [
            "div.tc-drag-thumb",
            "div.slide-block",
            "div.tc-slider-normal",
            "div[aria-label='拖动下方滑块完成拼图']"
        ]

        for selector in slider_selectors:
            try:
                slider = driver.find_element(By.CSS_SELECTOR, selector)
                print(f"成功找到可拖动滑块，使用选择器: {selector}")
                break
            except:
                continue

        if slider is None:
            print("无法找到可拖动滑块元素")
            return
        # 确保distance不为None且为有效值
        if distance is not None and distance > 0:
            print("开始滑动验证...")
            # 拖动滑块
            slide_verify(driver, slider, distance)
        else:
            print("无法进行滑动验证：无效的滑动距离")
            return

        # 等待验证完成
        time.sleep(2)
        print("验证码处理完成")

        # 等待一段时间查看结果
        time.sleep(5)
    except Exception as e:
        print(f"发生错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 关闭浏览器
        driver.quit()

if __name__ == "__main__":
    main()
