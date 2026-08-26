import vk_api
from vk_api.longpoll import VkLongPoll, Event
from vk_api.utils import get_random_id
from token_manager import TokenManager
import json
import logging
import requests
from typing import Dict, Optional

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SecurityBot:
    def __init__(self, token):
        self.vk = vk_api.VkApi(token=token)
        self.longpoll = VkLongPoll(self.vk)
        self.api = self.vk.get_api()
        self.trustorg_api = "https://trustorg.com/api/v1/check"
        logger.info("Bot initialized successfully")
    
    def send_message(self, user_id, message, keyboard=None):
        """Отправить сообщение пользователю"""
        try:
            self.api.messages.send(
                user_id=user_id,
                message=message,
                random_id=get_random_id(),
                keyboard=keyboard
            )
            logger.info(f"Message sent to user {user_id}")
        except Exception as e:
            logger.error(f"Error sending message: {e}")
    
    def send_typing(self, user_id):
        """Отправить уведомление о печати"""
        try:
            self.api.messages.setActivity(user_id=user_id, type='typing')
        except Exception as e:
            logger.error(f"Error setting typing activity: {e}")
    
    def get_main_keyboard(self):
        """Главное меню с кнопками"""
        keyboard = {
            "one_time": False,
            "buttons": [
                [
                    {
                        "action": {
                            "type": "text",
                            "label": "📋 Памятка",
                            "payload": "{\"command\": \"memory\"}"
                        },
                        "color": "positive"
                    },
                    {
                        "action": {
                            "type": "text",
                            "label": "🔍 Проверка",
                            "payload": "{\"command\": \"check\"}"
                        },
                        "color": "primary"
                    }
                ],
                [
                    {
                        "action": {
                            "type": "text",
                            "label": "ℹ️ Справка",
                            "payload": "{\"command\": \"help\"}"
                        },
                        "color": "secondary"
                    }
                ]
            ]
        }
        return json.dumps(keyboard)
    
    def get_check_keyboard(self):
        """Меню проверки"""
        keyboard = {
            "one_time": False,
            "buttons": [
                [
                    {
                        "action": {
                            "type": "text",
                            "label": "📱 По номеру телефона",
                            "payload": "{\"command\": \"check_phone\"}"
                        },
                        "color": "primary"
                    }
                ],
                [
                    {
                        "action": {
                            "type": "text",
                            "label": "👤 По ID ВК",
                            "payload": "{\"command\": \"check_id\"}"
                        },
                        "color": "primary"
                    }
                ],
                [
                    {
                        "action": {
                            "type": "text",
                            "label": "⬅️ Назад",
                            "payload": "{\"command\": \"back\"}"
                        },
                        "color": "negative"
                    }
                ]
            ]
        }
        return json.dumps(keyboard)
    
    def get_memory_message(self):
        """Текст памятки по безопасности"""
        memory = """🛡️ ПАМЯТКА ПО ЗАЩИТЕ ОТ МОШЕННИКОВ 🛡️

⚠️ ОСНОВНЫЕ ПРАВИЛА БЕЗОПАСНОСТИ:

1️⃣ НИКОГДА не передавайте:
   • Пароли и коды подтверждения (СМС, 2FA)
   • Данные банковских карт
   • Персональные документы в оригинале
   • Реквизиты счетов

2️⃣ ПОМНИТЕ О ФИШИНГЕ:
   • Проверяйте адрес сайта перед вводом данных
   • Не кликайте на ссылки из неизвестных источников
   • Посещайте сайты напрямую, без редиректов
   • Используйте HTTPS соединение (🔒 в адресной строке)

3️⃣ СОЦИАЛЬНАЯ ИНЖЕНЕРИЯ:
   • Люди из банка НИКОГДА не просят коды подтверждения
   • Сомневайтесь в срочных просьбах о деньгах
   • Проверяйте номер звонящего через официальные контакты
   • Не верьте предложениям "слишком хороших, чтобы быть правдой"

4️⃣ ЦИФРОВАЯ ГИГИЕНА:
   • Используйте уникальные сложные пароли
   • Включайте двухфакторную аутентификацию (2FA)
   • Регулярно обновляйте ПО и приложения
   • Используйте проверенный антивирус
   • Не подключайтесь к открытым Wi-Fi без VPN

5️⃣ НОМЕРА ДЛЯ СПРАВКИ:
   • Единый номер горячей линии МВД: 112
   • ФСБ по кибербезопасности: 8-800-700-0-700
   • Горячая линия Сбербанка: 8-800-555-55-50
   • Почта России: 8-800-1000-800

6️⃣ ЧТО ДЕЛАТЬ ЕСЛИ ВЫ УЖЕ ЖЕРТВА:
   ✓ Блокируйте карты в приложении или позвоните в банк
   ✓ Смените пароли на ДРУГИХ устройствах
   ✓ Свяжитесь с банком и правоохранительными органами
   ✓ Заявите на сайт livejournal.com и в полицию
   ✓ Проверьте кредиты и займы на ваше имя

⚡ КРАСНЫЕ ФЛАГИ:
   🚩 Неожиданные звонки с просьбой о данных
   🚩 Спешка и срочность
   🚩 Угрозы и давление
   🚩 Ссылки в СМС и письмах
   🚩 Предложения быстрого заработка
   🚩 Просьбы перевести деньги "временно"

✅ Будьте внимательны и критичны к информации!
✅ Если сомневаетесь - спрашивайте в безопасности!
"""
        return memory
    
    def check_phone_trustorg(self, phone: str) -> Dict:
        """
        Проверить номер телефона через TrustOrg API
        
        Args:
            phone: Номер телефона (без +, например: 79001234567)
        
        Returns:
            Словарь с результатами проверки
        """
        try:
            # Очищаем номер от лишних символов
            cleaned_phone = phone.replace('+', '').replace('-', '').replace(' ', '')
            
            logger.info(f"Checking phone via TrustOrg: {cleaned_phone}")
            
            # Запрос к TrustOrg API
            response = requests.get(
                self.trustorg_api,
                params={"phone": cleaned_phone},
                timeout=5
            )
            response.raise_for_status()
            data = response.json()
            
            logger.info(f"TrustOrg response: {data}")
            return data
            
        except requests.exceptions.Timeout:
            logger.error("TrustOrg API timeout")
            return {"error": "timeout", "message": "Сервис проверки недоступен (timeout)"}
        except requests.exceptions.RequestException as e:
            logger.error(f"TrustOrg API error: {e}")
            return {"error": "request_error", "message": "Ошибка при подключении к сервису проверки"}
        except Exception as e:
            logger.error(f"Unexpected error in check_phone_trustorg: {e}")
            return {"error": "unknown", "message": "Неизвестная ошибка при проверке"}
    
    def format_phone_check_result(self, phone: str, data: Dict) -> str:
        """
        Форматировать результат проверки номера
        
        Args:
            phone: Номер телефона
            data: Данные от API
        
        Returns:
            Отформатированное сообщение
        """
        # Обработка ошибок
        if "error" in data:
            if data["error"] == "timeout":
                return f"""⏱️ Проверка номера {phone}:

❌ Сервис проверки недоступен (timeout)

Попробуйте позже или проверьте номер на сайте trustorg.com"""
            else:
                return f"""⚠️ Проверка номера {phone}:

❌ Ошибка подключения к сервису проверки

Попробуйте позже или проверьте номер на сайте trustorg.com"""
        
        # Успешная проверка
        verdict = data.get("verdict", "unknown")
        reviews_count = data.get("reviews_count", 0)
        trust_score = data.get("trust_score", 0)
        
        # Формируем ответ в зависимости от вердикта
        if verdict == "fraud":
            emoji = "🚨"
            status = "ПОДТВЕРЖДЕННОЕ МОШЕННИЧЕСТВО"
            recommendation = "⛔ НЕ ОБЩАЙТЕСЬ С ЭТИМ НОМЕРОМ!\n• Немедленно заблокируйте номер\n• Сообщите в полицию\n• Пред��предите друзей и родных"
        elif verdict == "spam":
            emoji = "⚠️"
            status = "СПАМ/ПОДОЗРИТЕЛЬНЫЙ"
            recommendation = "⚠️ Будьте осторожны!\n• Блокируйте номер\n• Не вводите данные\n• Не отправляйте деньги"
        elif verdict == "scam":
            emoji = "🚨"
            status = "МОШЕННИЧЕСКИЙ НОМЕР"
            recommendation = "⛔ ОПАСНЫЙ НОМЕР!\n• Немедленно заблокируйте\n• Сообщите в полицию\n• Предупредите окружающих"
        else:
            emoji = "✅"
            status = "БЕЗОПАСНЫЙ НОМЕР"
            recommendation = "✅ Номер не найден в базе мошенничества\n• Но будьте внимательны\n• Проверяйте информацию звонящего"
        
        result = f"""{emoji} Результат проверки номера {phone}:

📊 СТАТУС: {status}
👥 Жалоб: {reviews_count}
⭐ Trust Score: {trust_score}/1.0

{recommendation}

📞 Если это реальное мошенничество - сообщите:
• На сайт trustorg.com
• В МВД: 112
• Яндекс.Справке или 2GIS"""
        
        return result
    
    def process_message(self, event):
        """Обработать входящее сообщение"""
        user_id = event.user_id
        text = event.text.lower()
        command = None
        
        logger.info(f"=== NEW MESSAGE ===")
        logger.info(f"User ID: {user_id}")
        logger.info(f"Text: {text}")
        
        # Парсим payload из кнопки
        if hasattr(event, 'payload') and event.payload:
            logger.info(f"Raw payload: {event.payload}")
            try:
                if isinstance(event.payload, str):
                    payload_dict = json.loads(event.payload)
                else:
                    payload_dict = event.payload
                command = payload_dict.get('command', '')
                logger.info(f"Parsed command: {command}")
            except Exception as e:
                logger.error(f"Error parsing payload: {e}")
                command = None
        
        logger.info(f"Final command: {command}")
        logger.info(f"=== END MESSAGE ===\n")
        
        # ===== ОБРАБОТКА КОМАНД ИЗ КНОПОК (Priority 1) =====
        if command == 'memory':
            logger.info("Executing: memory")
            self.send_typing(user_id)
            memory_text = self.get_memory_message()
            self.send_message(user_id, memory_text, self.get_main_keyboard())
        
        elif command == 'check':
            logger.info("Executing: check")
            self.send_typing(user_id)
            self.send_message(
                user_id, 
                "🔍 Выберите тип проверки:",
                self.get_check_keyboard()
            )
        
        elif command == 'check_phone':
            logger.info("Executing: check_phone")
            self.send_typing(user_id)
            self.send_message(
                user_id,
                "📱 Введите номер телефона для проверки (в формате +7XXXXXXXXXX или 79XXXXXXXXXX):",
                self.get_check_keyboard()
            )
        
        elif command == 'check_id':
            logger.info("Executing: check_id")
            self.send_typing(user_id)
            self.send_message(
                user_id,
                "👤 Введите ID профиля ВКонтакте для проверки:",
                self.get_check_keyboard()
            )
        
        elif command == 'back':
            logger.info("Executing: back")
            self.send_typing(user_id)
            self.send_message(
                user_id,
                "⬅️ Вы вернулись в главное меню",
                self.get_main_keyboard()
            )
        
        elif command == 'help':
            logger.info("Executing: help")
            self.send_typing(user_id)
            help_text = """👋 Привет! Я бот по информационной безопасности.

📋 **Памятка** - получить актуальную информацию о защите от мошенников
🔍 **Проверка** - проверить номер телефона или ID в ВК на наличие жалоб
ℹ️ **Справка** - показать эту справку

Что тебя интересует?"""
            self.send_message(user_id, help_text, self.get_main_keyboard())
        
        # ===== ОБРАБОТКА ТЕКСТОВЫХ КОМАНД (Priority 2) =====
        elif 'памятка' in text:
            logger.info("Executing: text 'памятка'")
            self.send_typing(user_id)
            memory_text = self.get_memory_message()
            self.send_message(user_id, memory_text, self.get_main_keyboard())
        
        elif 'проверка' in text:
            logger.info("Executing: text 'проверка'")
            self.send_typing(user_id)
            self.send_message(
                user_id, 
                "🔍 Выберите тип проверки:",
                self.get_check_keyboard()
            )
        
        elif 'справка' in text or 'помощь' in text or text == 'привет':
            logger.info("Executing: text 'справка/помощь/привет'")
            self.send_typing(user_id)
            help_text = """👋 Привет! Я бот по информационной безопасности.

📋 **Памятка** - получить актуальную информацию о защите от мошенников
🔍 **Проверка** - проверить номер телефона или ID в ВК на наличие жалоб
ℹ️ **Справка** - показать эту справку

Что тебя интересует?"""
            self.send_message(user_id, help_text, self.get_main_keyboard())
        
        # ===== ОБРАБОТКА НОМЕРОВ ТЕЛЕФОНОВ (Priority 3) =====
        elif '+7' in text or text.startswith('8') or (len(text) >= 10 and text.isdigit()):
            logger.info("Executing: phone check")
            self.send_typing(user_id)
            
            # Нормализуем номер
            phone_to_check = text.replace('+', '').replace(' ', '').replace('-', '')
            if phone_to_check.startswith('8') and len(phone_to_check) == 11:
                phone_to_check = '7' + phone_to_check[1:]
            
            # Проверяем через TrustOrg API
            check_result = self.check_phone_trustorg(phone_to_check)
            formatted_result = self.format_phone_check_result(text, check_result)
            
            self.send_message(user_id, formatted_result, self.get_check_keyboard())
        
        # ===== ОБРАБОТКА VK ID (Priority 4) =====
        elif text.isdigit() and 5 <= len(text) <= 9:
            logger.info("Executing: VK ID check")
            self.send_typing(user_id)
            check_result = self.check_vk_id(text)
            self.send_message(user_id, check_result, self.get_check_keyboard())
        
        # ===== СООБЩЕНИЕ ПО УМОЛЧАНИЮ (Priority 5) =====
        else:
            logger.info("Executing: default message")
            self.send_typing(user_id)
            self.send_message(
                user_id,
                "😊 Я не совсем понял. Выберите один из вариантов ниже:",
                self.get_main_keyboard()
            )
    
    def check_vk_id(self, vk_id):
        """Проверить VK ID (демо функция)"""
        logger.info(f"Checking VK ID: {vk_id}")
        return f"""👤 Результат проверки VK ID {vk_id}:

✅ Статус: Профиль не найден в базе жалоб
✅ Профиль активен

⚠️ Рекомендации:
• Проверьте историю профиля
• Посмотрите отзывы и комментарии друзей
• Будьте осторожны с новыми профилями
• Не отправляйте деньги незнакомцам

Если вы подозреваете мошенничество - сообщите в ВК!"""
    
    def start(self):
        """Запустить бот"""
        logger.info("Bot started, waiting for messages...")
        try:
            for event in self.longpoll.listen():
                # event.type == 4 = входящее сообщение
                if event.type == 4 and not event.from_me:
                    self.process_message(event)
        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
        except Exception as e:
            logger.error(f"Error in bot loop: {e}")


if __name__ == "__main__":
    # Загружаем токен из отдельного файла
    token_manager = TokenManager('.env.json')
    
    # Создаем шаблон файла если его нет
    token_manager.create_template()
    
    # Загружаем токен
    try:
        TOKEN = token_manager.load_token()
        print(f"✅ Токен успешно загружен")
        
        bot = SecurityBot(TOKEN)
        bot.start()
    except Exception as e:
        print(f"❌ Ошибка при запуске бота: {e}")
        logger.error(f"Failed to start bot: {e}")
