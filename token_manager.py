import os
import json
from pathlib import Path

class TokenManager:
    """Менеджер для безопасного управления токенами"""
    
    def __init__(self, token_file='.env.json'):
        self.token_file = token_file
        self.token_file_path = Path(token_file)
    
    def load_token(self):
        """Загрузить токен из файла"""
        try:
            if not self.token_file_path.exists():
                raise FileNotFoundError(
                    f"\n❌ Файл {self.token_file} не найден!\n"
                    f"Создайте файл с содержимым:\n"
                    f'{{ "vk_token": "YOUR_VK_GROUP_TOKEN_HERE" }}\n'
                )
            
            with open(self.token_file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            token = data.get('vk_token')
            if not token or token == 'YOUR_VK_GROUP_TOKEN_HERE':
                raise ValueError(
                    f"\n❌ Токен не установлен в файле {self.token_file}!\n"
                    f"Откройте файл и замените 'YOUR_VK_GROUP_TOKEN_HERE' на ваш реальный токен."
                )
            
            return token
        
        except FileNotFoundError as e:
            print(str(e))
            exit(1)
        except json.JSONDecodeError:
            print(f"\n❌ Ошибка: файл {self.token_file} содержит некорректный JSON!")
            exit(1)
        except ValueError as e:
            print(str(e))
            exit(1)
    
    def create_template(self):
        """Создать шаблон файла с токеном"""
        if not self.token_file_path.exists():
            template = {
                "vk_token": "YOUR_VK_GROUP_TOKEN_HERE"
            }
            with open(self.token_file_path, 'w', encoding='utf-8') as f:
                json.dump(template, f, indent=2, ensure_ascii=False)
            print(f"✅ Создан шаблон файла {self.token_file}")
            print(f"📝 Отредактируйте файл и добавьте ваш токен")
            return False
        return True


if __name__ == "__main__":
    # Тестирование
    token_manager = TokenManager()
    token_manager.create_template()
    try:
        token = token_manager.load_token()
        print(f"✅ Токен успешно загружен: {token[:10]}...")
    except Exception as e:
        print(f"❌ Ошибка при загрузке токена: {e}")
