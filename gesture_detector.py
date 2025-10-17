import cv2
import mediapipe as mp
import pyautogui
import time
import sys
import numpy as np

print("🎯 Запуск системы управления курсором через жесты...")

# Проверяем наличие камеры
def check_camera():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Ошибка: Камера не найдена!")
        print("Проверьте:")
        print("1. Камера подключена и работает")
        print("2. Нет других программ, использующих камеру")
        print("3. Разрешения на доступ к камере")
        return None
    else:
        print("✅ Камера найдена и готова к работе")
        return cap

# Инициализация камеры
cap = check_camera()
if cap is None:
    sys.exit()

# Настройки экрана
screen_w, screen_h = pyautogui.size()
print(f"📺 Размер экрана: {screen_w}x{screen_h}")

# Инициализация MediaPipe
try:
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )
    mp_draw = mp.solutions.drawing_utils
    print("✅ MediaPipe инициализирован")
except Exception as e:
    print(f"❌ Ошибка MediaPipe: {e}")
    cap.release()
    sys.exit()

print("\n🎮 Управление жестами:")
print("👆 Указательный палец поднят - ДВИЖЕНИЕ КУРСОРА")
print("✊ Все пальцы сжаты - КЛИК МЫШКОЙ")
print("❌ Нажмите 'Q' в окне камеры для выхода")
print("🔴 Нажмите 'H' чтобы скрыть/показать окно камеры")

show_camera = True
last_click_time = 0
click_delay = 1.0

# Цветовая схема
COLORS = {
    'background': (40, 40, 40),
    'primary': (0, 150, 255),  # Оранжевый
    'success': (0, 255, 150),  # Зеленый
    'danger': (0, 100, 255),   # Красный
    'warning': (0, 255, 255),  # Желтый
    'text': (255, 255, 255),   # Белый
    'accent': (255, 100, 0)    # Голубой
}

def create_gradient_background(width, height):
    """Создает градиентный фон"""
    background = np.zeros((height, width, 3), dtype=np.uint8)
    for i in range(height):
        # Градиент от темно-синего к фиолетовому
        ratio = i / height
        r = int(40 + ratio * 30)
        g = int(40 + ratio * 20)
        b = int(60 + ratio * 40)
        background[i, :] = (b, g, r)
    return background

def draw_rounded_rect(img, rect, color, corner_radius=20):
    """Рисует прямоугольник со скругленными углами"""
    x, y, w, h = rect
    # Углы
    cv2.ellipse(img, (x + corner_radius, y + corner_radius), 
                (corner_radius, corner_radius), 180, 0, 90, color, -1)
    cv2.ellipse(img, (x + w - corner_radius, y + corner_radius), 
                (corner_radius, corner_radius), 270, 0, 90, color, -1)
    cv2.ellipse(img, (x + corner_radius, y + h - corner_radius), 
                (corner_radius, corner_radius), 90, 0, 90, color, -1)
    cv2.ellipse(img, (x + w - corner_radius, y + h - corner_radius), 
                (corner_radius, corner_radius), 0, 0, 90, color, -1)
    
    # Прямоугольные части
    cv2.rectangle(img, (x + corner_radius, y), 
                 (x + w - corner_radius, y + h), color, -1)
    cv2.rectangle(img, (x, y + corner_radius), 
                 (x + w, y + h - corner_radius), color, -1)

def draw_ui(img, gesture, cursor_pos, fps):
    """Рисует красивый интерфейс"""
    h, w = img.shape[:2]
    
    # Градиентный фон
    background = create_gradient_background(w, h)
    img[:] = background
    
    # Верхняя панель
    draw_rounded_rect(img, (10, 10, w-20, 80), COLORS['background'], 15)
    
    # Заголовок
    cv2.putText(img, "Gesture Mouse Control", (30, 45), 
               cv2.FONT_HERSHEY_SIMPLEX, 1, COLORS['text'], 2)
    
    # Статус жеста
    status_color = COLORS['warning']
    status_text = "Ожидание жеста"
    
    if gesture == "moving":
        status_color = COLORS['success']
        status_text = "👆 ДВИЖЕНИЕ КУРСОРА"
    elif gesture == "click":
        status_color = COLORS['danger']
        status_text = "✊ КЛИК!"
    
    cv2.putText(img, status_text, (30, 75), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
    
    # Панель информации
    draw_rounded_rect(img, (10, h-120, w-20, 110), COLORS['background'], 15)
    
    # Информация
    info_lines = [
        f"Курсор: {cursor_pos[0]}x{cursor_pos[1]}",
        f"Экран: {screen_w}x{screen_h}",
        f"FPS: {fps}",
        "Q-выход | H-скрыть камеру | R-сброс"
    ]
    
    for i, line in enumerate(info_lines):
        cv2.putText(img, line, (30, h-85 + i*20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLORS['text'], 1)
    
    # Иконки жестов
    gesture_icons = [
        ("👆", "Указательный палец", "Движение"),
        ("✊", "Кулак", "Клик")
    ]
    
    icon_x = w - 200
    for i, (icon, name, action) in enumerate(gesture_icons):
        y_pos = 120 + i*60
        draw_rounded_rect(img, (icon_x, y_pos, 180, 50), COLORS['primary'], 10)
        cv2.putText(img, icon, (icon_x + 20, y_pos + 35), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, COLORS['text'], 2)
        cv2.putText(img, name, (icon_x + 60, y_pos + 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLORS['text'], 1)
        cv2.putText(img, action, (icon_x + 60, y_pos + 40), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLORS['text'], 1)

def is_index_finger_up(landmarks):
    """Проверяет поднят ли только указательный палец"""
    try:
        finger_tips = [8, 12, 16, 20]
        finger_states = []
        
        for tip in finger_tips:
            if landmarks[tip].y < landmarks[tip-2].y:
                finger_states.append(True)
            else:
                finger_states.append(False)
        
        return finger_states[0] and not any(finger_states[1:])
    except:
        return False

def is_fist(landmarks):
    """Проверяет сжат ли кулак"""
    try:
        finger_tips = [8, 12, 16, 20]
        fist = True
        
        for tip in finger_tips:
            if landmarks[tip].y < landmarks[tip-2].y:
                fist = False
                break
        return fist
    except:
        return False

# Переменные для FPS
fps_counter = 0
fps_time = time.time()
current_fps = 0

print("\n🚀 Запуск основного цикла с красивым дизайном...")

try:
    while True:
        # FPS расчет
        fps_counter += 1
        if time.time() - fps_time >= 1.0:
            current_fps = fps_counter
            fps_counter = 0
            fps_time = time.time()

        # Читаем кадр с камеры
        success, img = cap.read()
        if not success:
            continue
        
        # Переворачиваем изображение
        img = cv2.flip(img, 1)
        h, w = img.shape[:2]
        
        # Создаем красивый UI
        gesture_type = "waiting"
        cursor_position = (0, 0)
        
        # Обрабатываем жесты
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = hands.process(img_rgb)
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Рисуем landmarks с красивыми цветами
                mp_draw.draw_landmarks(
                    img, 
                    hand_landmarks, 
                    mp_hands.HAND_CONNECTIONS,
                    mp_draw.DrawingSpec(color=COLORS['primary'], thickness=2, circle_radius=3),
                    mp_draw.DrawingSpec(color=COLORS['accent'], thickness=2, circle_radius=2)
                )
                
                landmarks = hand_landmarks.landmark
                
                # Координаты указательного пальца
                index_finger = landmarks[8]
                cursor_x = int(index_finger.x * screen_w)
                cursor_y = int(index_finger.y * screen_h)
                cursor_position = (cursor_x, cursor_y)
                
                # Ограничиваем координаты
                cursor_x = max(0, min(cursor_x, screen_w-1))
                cursor_y = max(0, min(cursor_y, screen_h-1))
                
                # ЖЕСТ 1: Движение курсора
                if is_index_finger_up(landmarks):
                    pyautogui.moveTo(cursor_x, cursor_y)
                    gesture_type = "moving"
                
                # ЖЕСТ 2: Клик
                if is_fist(landmarks):
                    current_time = time.time()
                    if current_time - last_click_time > click_delay:
                        pyautogui.click()
                        last_click_time = current_time
                        gesture_type = "click"
        
        # Рисуем интерфейс
        draw_ui(img, gesture_type, cursor_position, current_fps)
        
        # Показываем окно камеры
        if show_camera:
            cv2.imshow("🎮 Gesture Mouse - Управление жестами", img)
        
        # Обработка клавиш
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('h'):
            show_camera = not show_camera
            if not show_camera:
                cv2.destroyAllWindows()
            else:
                print("📷 Окно камеры показано")
        elif key == ord('r'):
            print("🔄 Сброс системы")
            last_click_time = 0

except KeyboardInterrupt:
    print("\n⚠️ Программа прервана пользователем")

except Exception as e:
    print(f"❌ Произошла ошибка: {e}")

finally:
    print("\n🧹 Очистка ресурсов...")
    cap.release()
    cv2.destroyAllWindows()
    print("✅ Программа завершена! Спасибо за использование! 🎉")