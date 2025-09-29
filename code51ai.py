from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.progressbar import ProgressBar
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.checkbox import CheckBox
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.popup import Popup
from kivy.uix.modalview import ModalView
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.core.clipboard import Clipboard
from kivy.clock import Clock
from kivy.properties import (StringProperty, NumericProperty, BooleanProperty, 
                           ListProperty, ObjectProperty)
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp, sp
import numpy as np
import re
import random
import time
import threading
import json
from collections import Counter, defaultdict
import math
import os
from datetime import datetime
import hashlib

# Система авторизации
class AuthManager:
    def __init__(self):
        self.users_file = "users.json"
        self.current_user = None
        self.users = self.load_users()
    
    def load_users(self):
        """Загружает пользователей из файла"""
        try:
            if os.path.exists(self.users_file):
                with open(self.users_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        return {}
    
    def save_users(self):
        """Сохраняет пользователей в файл"""
        try:
            with open(self.users_file, 'w', encoding='utf-8') as f:
                json.dump(self.users, f, ensure_ascii=False, indent=2)
            return True
        except:
            return False
    
    def hash_password(self, password):
        """Хеширует пароль"""
        salt = "neural_chat_salt_2024"
        return hashlib.sha256((password + salt).encode()).hexdigest()
    
    def register(self, username, password):
        """Регистрирует нового пользователя"""
        if username in self.users:
            return False, "Пользователь уже существует"
        
        if len(username) < 3:
            return False, "Имя пользователя должно содержать минимум 3 символа"
        
        if len(password) < 4:
            return False, "Пароль должен содержать минимум 4 символа"
        
        self.users[username] = {
            'password_hash': self.hash_password(password),
            'created_at': datetime.now().isoformat(),
            'last_login': None
        }
        
        if self.save_users():
            return True, "Пользователь успешно зарегистрирован"
        else:
            return False, "Ошибка при сохранении пользователя"
    
    def login(self, username, password):
        """Авторизует пользователя"""
        if username not in self.users:
            return False, "Пользователь не найден"
        
        if self.users[username]['password_hash'] != self.hash_password(password):
            return False, "Неверный пароль"
        
        self.users[username]['last_login'] = datetime.now().isoformat()
        self.save_users()
        self.current_user = username
        return True, "Успешный вход"
    
    def logout(self):
        """Выход пользователя"""
        self.current_user = None
        return True
    
    def get_user_data_key(self, data_type):
        """Генерирует ключ для данных пользователя"""
        if not self.current_user:
            return data_type
        return f"{data_type}_{self.current_user}"
    
    def delete_user(self, username):
        """Удаляет пользователя"""
        if username in self.users:
            del self.users[username]
            return self.save_users()
        return False

# Базовые классы виджетов
class CustomLabel(Label):
    pass

class CustomButton(Button):
    pass

class CustomTextInput(TextInput):
    pass

class CustomProgressBar(ProgressBar):
    pass

# Экран авторизации
class LoginScreen(Screen):
    def __init__(self, auth_manager=None, **kwargs):
        super().__init__(**kwargs)
        self.auth_manager = auth_manager
        self.create_widgets()
    
    def create_widgets(self):
        layout = BoxLayout(orientation='vertical', padding=dp(50), spacing=dp(20))
        
        # Заголовок
        title = CustomLabel(
            text="Нейро-Чат\nСистема",
            font_size=sp(24),
            bold=True,
            size_hint_y=0.3
        )
        layout.add_widget(title)
        
        # Поля ввода
        input_layout = BoxLayout(orientation='vertical', spacing=dp(15), size_hint_y=0.4)
        
        self.username_input = CustomTextInput(
            hint_text="Имя пользователя",
            multiline=False,
            font_size=sp(18),
            size_hint_y=None,
            height=dp(50)
        )
        input_layout.add_widget(self.username_input)
        
        self.password_input = CustomTextInput(
            hint_text="Пароль",
            multiline=False,
            font_size=sp(18),
            password=True,
            size_hint_y=None,
            height=dp(50)
        )
        input_layout.add_widget(self.password_input)
        
        layout.add_widget(input_layout)
        
        # Кнопки
        button_layout = BoxLayout(orientation='vertical', spacing=dp(10), size_hint_y=0.3)
        
        login_btn = CustomButton(
            text="Войти",
            font_size=sp(18),
            size_hint_y=None,
            height=dp(50)
        )
        login_btn.bind(on_press=self.login)
        button_layout.add_widget(login_btn)
        
        register_btn = CustomButton(
            text="Зарегистрироваться",
            font_size=sp(16),
            size_hint_y=None,
            height=dp(45)
        )
        register_btn.bind(on_press=self.register)
        button_layout.add_widget(register_btn)
        
        layout.add_widget(button_layout)
        
        self.add_widget(layout)
    
    def login(self, instance):
        if not self.auth_manager:
            self.show_popup("Ошибка", "Система авторизации не инициализирована")
            return
            
        username = self.username_input.text.strip()
        password = self.password_input.text
        
        if not username or not password:
            self.show_popup("Ошибка", "Заполните все поля")
            return
        
        success, message = self.auth_manager.login(username, password)
        if success:
            self.manager.current = 'main'
            self.clear_fields()
        else:
            self.show_popup("Ошибка входа", message)
    
    def register(self, instance):
        if not self.auth_manager:
            self.show_popup("Ошибка", "Система авторизации не инициализирована")
            return
            
        username = self.username_input.text.strip()
        password = self.password_input.text
        
        if not username or not password:
            self.show_popup("Ошибка", "Заполните все поля")
            return
        
        success, message = self.auth_manager.register(username, password)
        if success:
            self.show_popup("Успех", message)
            self.clear_fields()
        else:
            self.show_popup("Ошибка регистрации", message)
    
    def clear_fields(self):
        self.username_input.text = ""
        self.password_input.text = ""
    
    def show_popup(self, title, message):
        popup = Popup(
            title=title,
            content=Label(text=message, font_size=sp(16)),
            size_hint=(0.8, 0.4)
        )
        popup.open()

# Основной экран
class MainScreen(Screen):
    def __init__(self, auth_manager=None, **kwargs):
        super().__init__(**kwargs)
        self.auth_manager = auth_manager
        self.messenger_app = None
        self.create_widgets()
    
    def create_widgets(self):
        layout = BoxLayout(orientation='vertical')
        
        # Верхняя панель с информацией о пользователе
        top_bar = BoxLayout(
            size_hint_y=None,
            height=dp(40),
            padding=dp(5)
        )
        
        # Проверяем, что auth_manager существует
        user_text = "Пользователь: Не авторизован"
        if self.auth_manager and self.auth_manager.current_user:
            user_text = f"Пользователь: {self.auth_manager.current_user}"
            
        user_label = CustomLabel(
            text=user_text,
            font_size=sp(14)
        )
        top_bar.add_widget(user_label)
        
        logout_btn = CustomButton(
            text="Выйти",
            size_hint_x=None,
            width=dp(100)
        )
        logout_btn.bind(on_press=self.logout)
        top_bar.add_widget(logout_btn)
        
        layout.add_widget(top_bar)
        
        # Создаем и добавляем MessengerApp
        self.messenger_app = MessengerApp()
        if self.auth_manager:
            self.messenger_app.auth_manager = self.auth_manager
        layout.add_widget(self.messenger_app)
        
        self.add_widget(layout)
    
    def logout(self, instance):
        if self.auth_manager:
            self.auth_manager.logout()
        self.manager.current = 'login'

# Классы для обработки текста и анализа
class TopicAnalyzer:
    def __init__(self):
        self.topics = {
            'programming': {
                'keywords': ['программирование', 'код', 'python', 'алгоритм', 'функция', 'класс', 'объект'],
                'responses': [
                    "Программирование - это увлекательно! Какой язык вы предпочитаете?",
                    "Интересная тема! Я тоже люблю разбираться в коде.",
                    "Программирование требует внимательности и логического мышления."
                ]
            },
            'ai_ml': {
                'keywords': ['искусственный интеллект', 'машинное обучение', 'нейросеть', 'алгоритм'],
                'responses': [
                    "Искусственный интеллект быстро развивается!",
                    "Машинное обучение открывает много возможностей.",
                    "Нейросети - это fascinating технология!"
                ]
            },
            'weather': {
                'keywords': ['погода', 'солнце', 'дождь', 'снег', 'температура'],
                'responses': [
                    "Погода действительно влияет на настроение!",
                    "Интересно, какая погода будет завтра?",
                    "Люблю наблюдать за изменениями погоды."
                ]
            },
            'general': {
                'keywords': ['привет', 'здравствуй', 'как дела', 'что нового'],
                'responses': [
                    "Привет! Рад общению с вами!",
                    "Здравствуйте! Как проходит ваш день?",
                    "Приветствую! О чем хотели бы поговорить?"
                ]
            }
        }
    
    def analyze_topic(self, text):
        words = preprocess_text_with_punctuation(text)
        word_freq = Counter(words)
        
        topic_scores = {}
        
        for topic, data in self.topics.items():
            score = 0
            for keyword in data['keywords']:
                if keyword in word_freq:
                    score += word_freq[keyword] * 2
            
            if len(words) > 0:
                score = score / len(words)
            
            topic_scores[topic] = score
        
        if topic_scores:
            best_topic = max(topic_scores.items(), key=lambda x: x[1])
            if best_topic[1] > 0.1:
                return best_topic[0]
        
        return 'general'
    
    def get_topic_response(self, topic):
        if topic in self.topics:
            return random.choice(self.topics[topic]['responses'])
        return random.choice(self.topics['general']['responses'])

class TextProcessor:
    @staticmethod
    def calculate_text_similarity(text1, text2):
        words1 = set(preprocess_text_with_punctuation(text1))
        words2 = set(preprocess_text_with_punctuation(text2))
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return intersection / union if union > 0 else 0.0
    
    @staticmethod
    def extract_key_phrases(text, max_phrases=3):
        words = preprocess_text_with_punctuation(text)
        if len(words) < 3:
            return words
        
        phrases = []
        for i in range(len(words) - 1):
            phrases.append(f"{words[i]} {words[i+1]}")
        
        for i in range(len(words) - 2):
            phrases.append(f"{words[i]} {words[i+1]} {words[i+2]}")
        
        phrase_freq = Counter(phrases)
        return [phrase for phrase, _ in phrase_freq.most_common(max_phrases)]
    
    @staticmethod
    def calculate_text_complexity(text):
        words = preprocess_text_with_punctuation(text)
        if not words:
            return 0
        
        avg_word_length = sum(len(word) for word in words) / len(words)
        unique_ratio = len(set(words)) / len(words)
        complex_words = [word for word in words if len(word) > 6]
        complex_ratio = len(complex_words) / len(words)
        
        return (avg_word_length * 0.4 + unique_ratio * 0.3 + complex_ratio * 0.3)
    
    @staticmethod
    def generate_question_from_text(text):
        words = preprocess_text_with_punctuation(text)
        if len(words) < 3:
            return "Расскажите подробнее?"
        
        key_phrases = TextProcessor.extract_key_phrases(text, 2)
        if key_phrases:
            return f"Что вы думаете о {key_phrases[0]}?"
        
        return "Что вы об этом думаете?"
    
    @staticmethod
    def detect_sentiment(text):
        positive_words = ['хорошо', 'отлично', 'прекрасно', 'замечательно', 'рад', 'счастлив', 'ура']
        negative_words = ['плохо', 'ужасно', 'грустно', 'печаль', 'злой', 'разочарован']
        
        words = preprocess_text_with_punctuation(text)
        positive_count = sum(1 for word in words if word in positive_words)
        negative_count = sum(1 for word in words if word in negative_words)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'

class ConversationMemory:
    def __init__(self, auth_manager, max_messages=100):
        self.auth_manager = auth_manager
        self.max_messages = max_messages
        self.conversations = []
        self.user_preferences = defaultdict(list)
        self.conversation_stats = {
            'total_messages': 0,
            'topics_discussed': set(),
            'first_conversation_date': None,
            'last_conversation_date': None
        }
        self.load_conversations()
    
    def get_storage_key(self):
        if self.auth_manager:
            return self.auth_manager.get_user_data_key("conversations")
        return "conversations"
    
    def load_conversations(self):
        """Загружает диалоги из файла"""
        try:
            filename = f"{self.get_storage_key()}.json"
            if os.path.exists(filename):
                with open(filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.conversations = data.get('conversations', [])
                    self.conversation_stats = data.get('stats', self.conversation_stats)
        except Exception as e:
            print(f"Ошибка загрузки диалогов: {e}")
    
    def save_conversations(self):
        """Сохраняет диалоги в файл"""
        try:
            filename = f"{self.get_storage_key()}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump({
                    'conversations': self.conversations,
                    'stats': self.conversation_stats
                }, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Ошибка сохранения диалогов: {e}")
            return False
    
    def add_message(self, user_message, ai_response, topic):
        timestamp = time.time()
        conversation = {
            'user': user_message,
            'ai': ai_response,
            'topic': topic,
            'timestamp': timestamp,
            'date': datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
        }
        self.conversations.append(conversation)
        
        self.conversation_stats['total_messages'] += 2
        self.conversation_stats['topics_discussed'].add(topic)
        
        if not self.conversation_stats['first_conversation_date']:
            self.conversation_stats['first_conversation_date'] = timestamp
        self.conversation_stats['last_conversation_date'] = timestamp
        
        if topic != 'general':
            self.user_preferences[topic].append(timestamp)
        
        if len(self.conversations) > self.max_messages:
            removed = self.conversations.pop(0)
            remaining_topics = set(conv['topic'] for conv in self.conversations)
            self.conversation_stats['topics_discussed'] = remaining_topics
        
        self.save_conversations()
    
    def get_conversation_history(self, limit=10):
        return self.conversations[-limit:]
    
    def get_user_topics(self, limit=5):
        topic_counts = Counter([conv['topic'] for conv in self.conversations])
        return [topic for topic, _ in topic_counts.most_common(limit)]
    
    def find_similar_conversations(self, current_message, limit=3):
        similar_conversations = []
        
        for conv in self.conversations[-15:]:
            similarity = TextProcessor.calculate_text_similarity(
                current_message, conv['user']
            )
            if similarity > 0.3:
                similar_conversations.append((conv, similarity))
        
        similar_conversations.sort(key=lambda x: x[1], reverse=True)
        return [conv for conv, _ in similar_conversations[:limit]]
    
    def clear_memory(self):
        self.conversations.clear()
        self.user_preferences.clear()
        self.conversation_stats = {
            'total_messages': 0,
            'topics_discussed': set(),
            'first_conversation_date': None,
            'last_conversation_date': None
        }
        self.save_conversations()
    
    def export_conversations(self, filename=None):
        if not filename:
            filename = f"{self.get_storage_key()}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump({
                    'conversations': self.conversations,
                    'stats': self.conversation_stats,
                    'export_date': datetime.now().isoformat()
                }, f, ensure_ascii=False, indent=2)
            return True, filename
        except Exception as e:
            return False, str(e)
    
    def import_conversations(self, filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.conversations = data.get('conversations', [])
                self.conversation_stats = data.get('stats', self.conversation_stats)
            self.save_conversations()
            return True, "Диалоги успешно импортированы"
        except Exception as e:
            return False, f"Ошибка импорта: {str(e)}"
    
    def get_conversation_stats(self):
        stats = self.conversation_stats.copy()
        stats['unique_topics'] = len(stats['topics_discussed'])
        stats['conversation_count'] = len(self.conversations)
        
        if stats['first_conversation_date']:
            stats['first_conversation_date'] = datetime.fromtimestamp(
                stats['first_conversation_date']
            ).strftime('%Y-%m-%d %H:%M:%S')
        
        if stats['last_conversation_date']:
            stats['last_conversation_date'] = datetime.fromtimestamp(
                stats['last_conversation_date']
            ).strftime('%Y-%m-%d %H:%M:%S')
        
        return stats

class ResponseGenerator:
    def __init__(self, neural_network, topic_analyzer, conversation_memory):
        self.nn = neural_network
        self.topic_analyzer = topic_analyzer
        self.memory = conversation_memory
        self.response_strategies = {
            'question': self._generate_question_response,
            'statement': self._generate_statement_response,
            'emotional': self._generate_emotional_response
        }
    
    def generate_response(self, user_message):
        topic = self.topic_analyzer.analyze_topic(user_message)
        sentiment = TextProcessor.detect_sentiment(user_message)
        similar_convs = self.memory.find_similar_conversations(user_message)
        
        message_type = self._classify_message_type(user_message)
        
        if similar_convs and random.random() < 0.3:
            response = random.choice(similar_convs)['ai']
        else:
            response = self.response_strategies[message_type](user_message, topic, sentiment)
        
        self.memory.add_message(user_message, response, topic)
        
        return response
    
    def _classify_message_type(self, text):
        text_lower = text.lower()
        
        if any(marker in text_lower for marker in ['?', 'что', 'как', 'почему', 'когда']):
            return 'question'
        elif any(marker in text_lower for marker in ['!', 'ура', 'ого', 'здорово', 'грустно']):
            return 'emotional'
        else:
            return 'statement'
    
    def _generate_question_response(self, user_message, topic, sentiment):
        base_response = self.topic_analyzer.get_topic_response(topic)
        
        if sentiment == 'positive':
            emotional_prefix = random.choice(["Отлично! ", "Замечательно! ", "Рад слышать! "])
        elif sentiment == 'negative':
            emotional_prefix = random.choice(["Понимаю... ", "Сочувствую... ", "Вижу... "])
        else:
            emotional_prefix = ""
        
        user_topics = self.memory.get_user_topics()
        if user_topics and random.random() < 0.4:
            personal_topic = random.choice(user_topics)
            personal_response = self.topic_analyzer.get_topic_response(personal_topic)
            return f"{emotional_prefix}{base_response} Кстати, о {personal_topic}... {personal_response}"
        
        return f"{emotional_prefix}{base_response}"
    
    def _generate_statement_response(self, user_message, topic, sentiment):
        if self.nn and random.random() < 0.6:
            try:
                nn_response = self.nn.generate_text(
                    user_message, 
                    length=random.randint(8, 15),
                    temperature=0.7
                )
                nn_response = format_generated_text(nn_response)
                base_response = self.topic_analyzer.get_topic_response(topic)
                return f"{base_response} {nn_response}"
            except:
                pass
        
        question = TextProcessor.generate_question_from_text(user_message)
        base_response = self.topic_analyzer.get_topic_response(topic)
        
        return f"{base_response} {question}"
    
    def _generate_emotional_response(self, user_message, topic, sentiment):
        if sentiment == 'positive':
            emotional_words = ['Отлично!', 'Замечательно!', 'Я рад за вас!', 'Восхитительно!']
        elif sentiment == 'negative':
            emotional_words = ['Понимаю...', 'Сочувствую.', 'Надеюсь, станет лучше!', 'Поддерживаю вас.']
        else:
            emotional_words = ['Интересно!', 'Понятно!', 'Замечательно!', 'Любопытно!']
        
        emotional_part = random.choice(emotional_words)
        topic_part = self.topic_analyzer.get_topic_response(topic)
        
        return f"{emotional_part} {topic_part}"

class SettingsModal(ModalView):
    def __init__(self, main_app, **kwargs):
        super().__init__(**kwargs)
        self.main_app = main_app
        self.size_hint = (0.95, 0.95)
        self.auto_dismiss = False
        self.create_settings_widgets()

    def create_settings_widgets(self):
        main_layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        
        notebook = TabbedPanel()
        notebook.do_default_tab = False
        notebook.tab_width = dp(100)
        
        # Основные настройки
        main_tab = TabbedPanelItem(text='Основные')
        main_tab_content = BoxLayout(orientation='vertical', padding=dp(5), spacing=dp(5))
        self.create_main_tab(main_tab_content)
        main_tab.add_widget(main_tab_content)
        notebook.add_widget(main_tab)
        
        # Активное обучение
        active_tab = TabbedPanelItem(text='Активное')
        active_tab_content = BoxLayout(orientation='vertical', padding=dp(5), spacing=dp(5))
        self.create_active_tab(active_tab_content)
        active_tab.add_widget(active_tab_content)
        notebook.add_widget(active_tab)
        
        # Данные
        data_tab = TabbedPanelItem(text='Данные')
        data_tab_content = BoxLayout(orientation='vertical', padding=dp(5), spacing=dp(5))
        self.create_data_tab(data_tab_content)
        data_tab.add_widget(data_tab_content)
        notebook.add_widget(data_tab)
        
        main_layout.add_widget(notebook)
        
        button_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        apply_button = CustomButton(text='Применить', size_hint_x=0.6)
        apply_button.bind(on_press=self.apply_settings)
        cancel_button = CustomButton(text='Закрыть', size_hint_x=0.4)
        cancel_button.bind(on_press=self.dismiss)
        
        button_layout.add_widget(apply_button)
        button_layout.add_widget(cancel_button)
        main_layout.add_widget(button_layout)
        
        self.add_widget(main_layout)

    def create_main_tab(self, parent):
        training_label = CustomLabel(
            text='Текст для обучения:', 
            size_hint_y=None, 
            height=dp(30),
            font_size=sp(14)
        )
        parent.add_widget(training_label)
        
        self.training_text = CustomTextInput(
            text='''Привет! Как твои дела? Что нового интересного?
Сегодня прекрасная погода для программирования.
Я изучаю машинное обучение и нейросети.
Искусственный интеллект - это будущее технологий.''',
            size_hint_y=0.3,
            multiline=True,
            font_size=sp(14)
        )
        parent.add_widget(self.training_text)
        
        text_buttons_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        paste_button = CustomButton(text='Вставить', size_hint_x=0.5)
        paste_button.bind(on_press=self.paste_from_clipboard)
        train_button = CustomButton(text='Обучить', size_hint_x=0.5)
        train_button.bind(on_press=self.start_training_process)
        
        text_buttons_layout.add_widget(paste_button)
        text_buttons_layout.add_widget(train_button)
        parent.add_widget(text_buttons_layout)
        
        params_layout = GridLayout(cols=1, size_hint_y=0.4, spacing=dp(5))
        
        epoch_layout = BoxLayout(size_hint_y=None, height=dp(40))
        epoch_layout.add_widget(CustomLabel(text='Эпохи:', size_hint_x=0.6, font_size=sp(14)))
        self.epochs_input = CustomTextInput(text='50', multiline=False, size_hint_x=0.4, font_size=sp(14))
        epoch_layout.add_widget(self.epochs_input)
        params_layout.add_widget(epoch_layout)
        
        window_layout = BoxLayout(size_hint_y=None, height=dp(40))
        window_layout.add_widget(CustomLabel(text='Окно:', size_hint_x=0.6, font_size=sp(14)))
        self.window_size_input = CustomTextInput(text='3', multiline=False, size_hint_x=0.4, font_size=sp(14))
        window_layout.add_widget(self.window_size_input)
        params_layout.add_widget(window_layout)
        
        temp_layout = BoxLayout(size_hint_y=None, height=dp(40))
        temp_layout.add_widget(CustomLabel(text='Температура:', size_hint_x=0.6, font_size=sp(14)))
        self.temperature_input = CustomTextInput(text='0.7', multiline=False, size_hint_x=0.4, font_size=sp(14))
        temp_layout.add_widget(self.temperature_input)
        params_layout.add_widget(temp_layout)
        
        parent.add_widget(params_layout)
        
        network_layout = GridLayout(cols=1, size_hint_y=0.4, spacing=dp(5))
        
        hidden_layout = BoxLayout(size_hint_y=None, height=dp(40))
        hidden_layout.add_widget(CustomLabel(text='Скрытый слой:', size_hint_x=0.6, font_size=sp(14)))
        self.hidden_size_input = CustomTextInput(text='64', multiline=False, size_hint_x=0.4, font_size=sp(14))
        hidden_layout.add_widget(self.hidden_size_input)
        network_layout.add_widget(hidden_layout)
        
        embed_layout = BoxLayout(size_hint_y=None, height=dp(40))
        embed_layout.add_widget(CustomLabel(text='Эмбеддинг:', size_hint_x=0.6, font_size=sp(14)))
        self.embedding_dim_input = CustomTextInput(text='50', multiline=False, size_hint_x=0.4, font_size=sp(14))
        embed_layout.add_widget(self.embedding_dim_input)
        network_layout.add_widget(embed_layout)
        
        lr_layout = BoxLayout(size_hint_y=None, height=dp(40))
        lr_layout.add_widget(CustomLabel(text='Скорость:', size_hint_x=0.6, font_size=sp(14)))
        self.learning_rate_input = CustomTextInput(text='0.001', multiline=False, size_hint_x=0.4, font_size=sp(14))
        lr_layout.add_widget(self.learning_rate_input)
        network_layout.add_widget(lr_layout)
        
        parent.add_widget(network_layout)

    def create_active_tab(self, parent):
        active_layout = GridLayout(cols=1, spacing=dp(10), padding=dp(10))
        
        active_check_layout = BoxLayout(size_hint_y=None, height=dp(40))
        active_check_layout.add_widget(CustomLabel(text='Активное обучение:', font_size=sp(14)))
        self.active_learning_check = CheckBox(active=self.main_app.active_learning)
        active_check_layout.add_widget(self.active_learning_check)
        active_layout.add_widget(active_check_layout)
        
        active_epoch_layout = BoxLayout(size_hint_y=None, height=dp(40))
        active_epoch_layout.add_widget(CustomLabel(text='Эпохи (акт.):', size_hint_x=0.6, font_size=sp(14)))
        self.active_learning_epochs_input = CustomTextInput(text='2', multiline=False, size_hint_x=0.4, font_size=sp(14))
        active_epoch_layout.add_widget(self.active_learning_epochs_input)
        active_layout.add_widget(active_epoch_layout)
        
        active_lr_layout = BoxLayout(size_hint_y=None, height=dp(40))
        active_lr_layout.add_widget(CustomLabel(text='Скорость (акт.):', size_hint_x=0.6, font_size=sp(14)))
        self.active_learning_rate_input = CustomTextInput(text='0.005', multiline=False, size_hint_x=0.4, font_size=sp(14))
        active_lr_layout.add_widget(self.active_learning_rate_input)
        active_layout.add_widget(active_lr_layout)
        
        parent.add_widget(active_layout)
        
        info_label = CustomLabel(
            text='Активное обучение позволяет нейросети обучаться на ваших сообщениях в реальном времени.',
            size_hint_y=None,
            height=dp(80),
            font_size=sp(12),
            text_size=(None, None)
        )
        info_label.bind(texture_size=info_label.setter('size'))
        parent.add_widget(info_label)

    def create_data_tab(self, parent):
        info_label = CustomLabel(
            text='Управление данными для обучения нейросети.',
            size_hint_y=None,
            height=dp(60),
            font_size=sp(14),
            text_size=(None, None)
        )
        parent.add_widget(info_label)
        
        data_buttons_layout = GridLayout(cols=2, size_hint_y=None, height=dp(120), spacing=dp(10))
        
        view_data_button = CustomButton(text='Просмотреть\nданные')
        view_data_button.bind(on_press=self.view_memory_data)
        
        clear_memory_button = CustomButton(text='Очистить\nпамять')
        clear_memory_button.bind(on_press=self.clear_memory_data)
        
        data_buttons_layout.add_widget(view_data_button)
        data_buttons_layout.add_widget(clear_memory_button)
        
        parent.add_widget(data_buttons_layout)

    def paste_from_clipboard(self, instance):
        try:
            text = Clipboard.paste()
            if text:
                self.training_text.text = text
        except:
            self.show_popup('Ошибка', 'Буфер обмена пуст.')

    def apply_settings(self, instance):
        try:
            epochs = int(self.epochs_input.text)
            window_size = int(self.window_size_input.text)
            temperature = float(self.temperature_input.text)
            hidden_size = int(self.hidden_size_input.text)
            embedding_dim = int(self.embedding_dim_input.text)
            learning_rate = float(self.learning_rate_input.text)

            self.main_app.epochs = str(epochs)
            self.main_app.window_size = str(window_size)
            self.main_app.temperature = str(temperature)
            self.main_app.hidden_size = hidden_size
            self.main_app.embedding_dim = embedding_dim
            self.main_app.learning_rate = learning_rate
            self.main_app.active_learning = self.active_learning_check.active
            self.main_app.active_learning_epochs = self.active_learning_epochs_input.text
            self.main_app.active_learning_rate = float(self.active_learning_rate_input.text)

            self.main_app.add_message("Система", "Настройки применены.")
            self.dismiss()
        except ValueError:
            self.show_popup('Ошибка', 'Пожалуйста, введите корректные значения.')

    def start_training_process(self, instance):
        self.main_app.start_training_process()

    def view_memory_data(self, instance):
        self.main_app.view_memory_data()

    def clear_memory_data(self, instance):
        self.main_app.clear_memory_data()

    def show_popup(self, title, message):
        popup = Popup(
            title=title, 
            content=Label(text=message, font_size=sp(16)), 
            size_hint=(0.8, 0.4)
        )
        popup.open()

class MessengerApp(BoxLayout):
    progress_value = NumericProperty(0.0)
    current_epoch_text = StringProperty("0")
    current_loss_text = StringProperty("0.0000")
    progress_status = StringProperty("Готов к обучению")
    auth_manager = ObjectProperty(None)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = dp(5)
        self.spacing = dp(5)
        
        # Initialize components
        self.nn = None
        self.topic_analyzer = TopicAnalyzer()
        self.conversation_memory = None
        self.response_generator = None
        
        # Settings
        self.epochs = "50"
        self.window_size = "3"
        self.temperature = "0.7"
        self.hidden_size = 64
        self.embedding_dim = 50
        self.learning_rate = 0.001
        
        # Active learning
        self.active_learning = False
        self.active_learning_epochs = "2"
        self.active_learning_rate = 0.005
        self.training_data = []
        
        # Training state
        self.is_training = False
        self.is_active_training = False
        self.settings_modal = None
        
        self.create_widgets()
        
    def on_auth_manager(self, instance, value):
        """Вызывается когда устанавливается auth_manager"""
        if value:
            self.conversation_memory = ConversationMemory(self.auth_manager)
            self.add_message("Система", f"Добро пожаловать, {self.auth_manager.current_user}! Для начала обучите нейросеть текстом.")

    def create_widgets(self):
        # Top frame with menu button and title
        top_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(5))
        self.menu_button = CustomButton(text='☰ Меню', size_hint_x=None, width=dp(100))
        self.menu_button.bind(on_press=self.toggle_settings)
        top_layout.add_widget(self.menu_button)
        
        self.title_label = CustomLabel(
            text='Умный Чат', 
            font_size=sp(18), 
            bold=True
        )
        top_layout.add_widget(self.title_label)
        
        self.add_widget(top_layout)
        
        # Progress frame
        progress_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(80), spacing=dp(2))
        self.progress_label = CustomLabel(
            text=self.progress_status, 
            size_hint_y=None, 
            height=dp(25),
            font_size=sp(14)
        )
        progress_layout.add_widget(self.progress_label)
        
        self.progress_bar = CustomProgressBar(max=100, value=self.progress_value)
        progress_layout.add_widget(self.progress_bar)
        
        progress_info_layout = BoxLayout(size_hint_y=None, height=dp(25))
        self.epoch_label = CustomLabel(
            text=self.current_epoch_text,
            font_size=sp(12)
        )
        self.loss_label = CustomLabel(
            text=self.current_loss_text,
            font_size=sp(12)
        )
        
        progress_info_layout.add_widget(self.epoch_label)
        progress_info_layout.add_widget(self.loss_label)
        progress_layout.add_widget(progress_info_layout)
        
        self.add_widget(progress_layout)
        
        # Chat area
        self.chat_scroll = ScrollView()
        self.chat_layout = BoxLayout(orientation='vertical', size_hint_y=None)
        self.chat_layout.bind(minimum_height=self.chat_layout.setter('height'))
        self.chat_scroll.add_widget(self.chat_layout)
        self.add_widget(self.chat_scroll)
        
        # Bottom input area
        bottom_layout = BoxLayout(
            orientation='vertical', 
            size_hint_y=None, 
            height=dp(120), 
            spacing=dp(5)
        )
        
        input_row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(5))
        self.message_input = CustomTextInput(
            hint_text='Введите сообщение...', 
            multiline=False,
            font_size=sp(16)
        )
        self.message_input.bind(on_text_validate=self.send_message)
        input_row.add_widget(self.message_input)
        
        self.send_button = CustomButton(
            text='➤', 
            size_hint_x=None, 
            width=dp(50)
        )
        self.send_button.bind(on_press=self.send_message)
        input_row.add_widget(self.send_button)
        
        bottom_layout.add_widget(input_row)
        
        button_row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(5))
        
        self.keyboard_button = CustomButton(
            text='⌨ Скрыть', 
            size_hint_x=0.5
        )
        self.keyboard_button.bind(on_press=self.hide_keyboard)
        button_row.add_widget(self.keyboard_button)
        
        self.clear_button = CustomButton(
            text='Очистить чат', 
            size_hint_x=0.5
        )
        self.clear_button.bind(on_press=self.clear_chat)
        button_row.add_widget(self.clear_button)
        
        bottom_layout.add_widget(button_row)
        
        self.add_widget(bottom_layout)

    def add_message(self, sender, message):
        message_label = CustomLabel(
            text=f"{sender}: {message}",
            size_hint_y=None,
            height=dp(50),
            text_size=(Window.width - dp(20), None),
            halign='left',
            valign='middle',
            font_size=sp(15)
        )
        message_label.bind(texture_size=message_label.setter('size'))
        self.chat_layout.add_widget(message_label)
        self.chat_scroll.scroll_to(message_label)

    def clear_chat(self, instance):
        self.chat_layout.clear_widgets()
        self.add_message("Система", "Чат очищен.")

    def toggle_settings(self, instance):
        if not self.settings_modal:
            self.settings_modal = SettingsModal(self)
        self.settings_modal.open()

    def hide_keyboard(self, instance):
        Window.release_keyboard()

    def add_to_memory_data(self, text):
        if text.strip():
            timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
            self.training_data.append({
                "text": text.strip(),
                "timestamp": timestamp,
                "type": "user_message"
            })

    def view_memory_data(self):
        if not self.training_data:
            self.show_popup("Данные в памяти", "Память обучения пуста.")
            return
        
        content = BoxLayout(orientation='vertical')
        scroll = ScrollView()
        text_layout = BoxLayout(orientation='vertical', size_hint_y=None)
        text_layout.bind(minimum_height=text_layout.setter('height'))
        
        total_texts = len(self.training_data)
        total_chars = sum(len(item["text"]) for item in self.training_data)
        total_words = sum(len(item["text"].split()) for item in self.training_data)
        
        stats_label = CustomLabel(
            text=f"=== СТАТИСТИКА ===\nЗаписей: {total_texts}\nСлов: {total_words}\nСимволов: {total_chars}\n\n=== ТЕКСТЫ ===",
            size_hint_y=None,
            height=dp(120),
            text_size=(None, None),
            font_size=sp(14)
        )
        stats_label.bind(texture_size=stats_label.setter('size'))
        text_layout.add_widget(stats_label)
        
        for i, item in enumerate(self.training_data):
            item_label = CustomLabel(
                text=f"{i+1}. [{item['timestamp']}]: {item['text']}\n",
                size_hint_y=None,
                text_size=(None, None),
                font_size=sp(12)
            )
            item_label.bind(texture_size=item_label.setter('size'))
            text_layout.add_widget(item_label)
        
        scroll.add_widget(text_layout)
        content.add_widget(scroll)
        
        close_button = CustomButton(
            text='Закрыть', 
            size_hint_y=None, 
            height=dp(50)
        )
        popup = Popup(
            title='Данные в памяти', 
            content=content, 
            size_hint=(0.95, 0.95)
        )
        close_button.bind(on_press=popup.dismiss)
        content.add_widget(close_button)
        
        popup.open()

    def clear_memory_data(self):
        if not self.training_data:
            self.show_popup("Очистка памяти", "Память уже пуста.")
            return
            
        content = BoxLayout(orientation='vertical', spacing=dp(10), padding=dp(10))
        content.add_widget(Label(
            text=f"Очистить {len(self.training_data)} записей из памяти?\nЭто действие нельзя отменить.",
            font_size=sp(16)
        ))
        
        button_layout = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        yes_button = CustomButton(text='Да')
        no_button = CustomButton(text='Нет')
        
        button_layout.add_widget(yes_button)
        button_layout.add_widget(no_button)
        content.add_widget(button_layout)
        
        popup = Popup(title='Подтверждение', content=content, size_hint=(0.8, 0.4))
        
        def clear_data(instance):
            self.training_data.clear()
            self.add_message("Система", "Память обучения очищена.")
            popup.dismiss()
            self.show_popup("Успех", "Память очищена.")
        
        yes_button.bind(on_press=clear_data)
        no_button.bind(on_press=popup.dismiss)
        popup.open()

    def show_popup(self, title, message):
        popup = Popup(
            title=title, 
            content=Label(text=message, font_size=sp(16)), 
            size_hint=(0.8, 0.4)
        )
        popup.open()

    def active_learning_update(self, user_message):
        if not self.active_learning or self.nn is None:
            return
        
        if self.is_training or self.is_active_training:
            Clock.schedule_once(lambda dt: self.active_learning_update(user_message), 2)
            return
        
        self.is_active_training = True
        
        try:
            self.add_to_memory_data(user_message)
            
            if self.training_data:
                all_training_text = "\n".join([item["text"] for item in self.training_data])
                
                if len(all_training_text.strip()) > 0:
                    def active_training_thread():
                        try:
                            epochs = int(self.active_learning_epochs)
                            learning_rate = self.active_learning_rate
                            window_size = int(self.window_size)
                            
                            Clock.schedule_once(
                                lambda dt: self.add_message("Система", f"Активное обучение началось ({epochs} эпох)"), 
                                0
                            )
                            
                            for epoch in range(epochs):
                                avg_loss = self.nn.train_single_epoch(all_training_text, window_size)
                                
                                Clock.schedule_once(
                                    lambda dt, e=epoch+1, total=epochs, loss=avg_loss: self.update_active_progress(e, total, loss), 
                                    0
                                )
                                
                                time.sleep(0.1)
                            
                            Clock.schedule_once(
                                lambda dt: self.add_message("Система", f"Активное обучение завершено (+{epochs} эпох)"), 
                                0
                            )
                            
                        except Exception as e:
                            Clock.schedule_once(
                                lambda dt: self.add_message("Система", f"Ошибка активного обучения: {str(e)}"), 
                                0
                            )
                        finally:
                            self.is_active_training = False
                    
                    threading.Thread(target=active_training_thread, daemon=True).start()
                else:
                    self.is_active_training = False
            else:
                self.is_active_training = False
            
        except Exception as e:
            self.add_message("Система", f"Ошибка активного обучения: {str(e)}")
            self.is_active_training = False

    def update_active_progress(self, epoch, total_epochs, loss):
        progress = (epoch / total_epochs) * 100
        self.progress_value = progress
        self.current_epoch_text = f"Акт. обучение: {epoch}/{total_epochs}"
        self.current_loss_text = f"Потеря: {loss:.4f}"
        
        if progress < 25:
            status = "Активное обучение..."
        elif progress < 50:
            status = "Активное обучение в процессе..."
        elif progress < 75:
            status = "Активное обучение на половине..."
        elif progress < 100:
            status = "Завершение активного обучения..."
        else:
            status = "Активное обучение завершено!"
        
        self.progress_status = status

    def update_progress(self, epoch, total_epochs, loss):
        progress = (epoch / total_epochs) * 100
        self.progress_value = progress
        self.current_epoch_text = f"Эпоха: {epoch}/{total_epochs}"
        self.current_loss_text = f"Потеря: {loss:.4f}"
        
        if progress < 25:
            status = "Начало обучения..."
        elif progress < 50:
            status = "Обучение в процессе..."
        elif progress < 75:
            status = "Обучение на половине..."
        elif progress < 100:
            status = "Завершение обучения..."
        else:
            status = "Обучение завершено!"
        
        self.progress_status = status

    def start_training_process(self):
        if self.is_training:
            self.show_popup("Внимание", "Обучение уже идет!")
            return
            
        text_data = self.settings_modal.training_text.text.strip()
        if not text_data:
            self.show_popup("Ошибка", "Пожалуйста, введите текст для обучения.")
            return

        self.is_training = True
        self.send_button.disabled = True
        self.menu_button.disabled = True

        try:
            epochs = int(self.epochs)
            window_size = int(self.window_size)
            temperature = float(self.temperature)
            hidden_size = self.hidden_size
            embedding_dim = self.embedding_dim
            learning_rate = self.learning_rate

            self.add_message("Система", f"Начинаем обучение на {epochs} эпох...")

            self.add_to_memory_data(text_data)

            processed_text = preprocess_text_with_punctuation(text_data)
            initial_vocabulary = list(set(processed_text))

            self.nn = ImprovedTextNeuralNetwork(
                vocabulary_size=len(initial_vocabulary), 
                hidden_size=hidden_size, 
                embedding_dim=embedding_dim, 
                learning_rate=learning_rate, 
                initial_vocabulary=initial_vocabulary
            )

            if self.conversation_memory:
                self.response_generator = ResponseGenerator(
                    self.nn, self.topic_analyzer, self.conversation_memory
                )

            def training_thread():
                try:
                    for epoch in range(epochs):
                        avg_loss = self.nn.train_single_epoch(text_data, window_size)
                        
                        Clock.schedule_once(
                            lambda dt, e=epoch+1, total=epochs, loss=avg_loss: self.update_progress(e, total, loss), 
                            0
                        )
                        
                        if (epoch + 1) % 10 == 0:
                            Clock.schedule_once(
                                lambda dt, e=epoch+1, total=epochs, loss=avg_loss: self.add_message(
                                    "Система", f"Эпоха {e}/{total}, Потеря: {loss:.4f}"
                                ), 
                                0
                            )
                    
                    Clock.schedule_once(
                        lambda dt: self.add_message("Система", "Обучение завершено!"), 
                        0
                    )
                    Clock.schedule_once(
                        lambda dt: self.update_progress(epochs, epochs, 0), 
                        0
                    )
                    
                except Exception as e:
                    Clock.schedule_once(
                        lambda dt: self.add_message("Система", f"Ошибка при обучении: {str(e)}"), 
                        0
                    )
                finally:
                    Clock.schedule_once(lambda dt: self.enable_ui(), 0)

            threading.Thread(target=training_thread, daemon=True).start()

        except Exception as e:
            self.add_message("Система", f"Ошибка обучения: {str(e)}")
            self.enable_ui()

    def enable_ui(self):
        self.is_training = False
        self.send_button.disabled = False
        self.menu_button.disabled = False

    def send_message(self, instance=None):
        if self.is_training:
            self.add_message("Система", "Пожалуйста, подождите завершения обучения.")
            return
            
        message = self.message_input.text.strip()
        if message:
            self.add_message("Вы", message)
            self.message_input.text = ""

            if self.active_learning and self.nn is not None:
                Clock.schedule_once(lambda dt: self.active_learning_update(message), 0.1)

            response = self.get_ai_response(message)
            self.add_message("Нейросеть", response)

    def get_ai_response(self, message):
        if self.nn is None:
            return "Нейросеть не обучена. Пожалуйста, обучите модель с помощью меню настроек."

        if self.response_generator:
            try:
                return self.response_generator.generate_response(message)
            except Exception as e:
                return f"Ошибка генерации ответа: {str(e)}"

        quality = self.estimate_model_quality()
        disclaimer = " (базовый режим)" if quality == "низкое" else ""
        
        processed_message = preprocess_text_with_punctuation(message)
        if not processed_message:
            return "Пожалуйста, введите осмысленное сообщение."

        topic = self.topic_analyzer.analyze_topic(message)
        base_response = self.topic_analyzer.get_topic_response(topic)
        
        return f"{base_response}{disclaimer}"

    def estimate_model_quality(self):
        progress = self.progress_value
        if progress < 30:
            return "низкое"
        elif progress < 70:
            return "среднее"
        else:
            return "высокое"

# Функции предобработки текста
def preprocess_text_with_punctuation(text):
    text = re.sub(r'([.!?,;:])', r' \1 ', text.lower())
    text = re.sub(r'([-–—])', r' \1 ', text)
    words = text.split()
    return words

def format_generated_text(text):
    text = re.sub(r'\s+([.!?,;:])', r'\1', text)
    text = re.sub(r'([-–—])\s+', r'\1', text)
    text = re.sub(r'([.!?])(\w)', r'\1 \2', text)
    text = re.sub(r'\s+,', ',', text)
    text = re.sub(r'\s+\.', '.', text)
    text = ' '.join(text.split())
    
    if text:
        text = text[0].upper() + text[1:]
    
    if text and text[-1] not in '.!?':
        text += '.'
    
    return text

# Класс нейросети
class ImprovedTextNeuralNetwork:
    def __init__(self, vocabulary_size, hidden_size, embedding_dim, learning_rate, initial_vocabulary):
        self.vocabulary_size = vocabulary_size
        self.hidden_size = hidden_size
        self.embedding_dim = embedding_dim
        self.learning_rate = learning_rate
        self.initial_vocabulary = initial_vocabulary
        
        self.word_to_index = {}
        self.index_to_word = {}
        self.create_vocabulary(initial_vocabulary)

        self.embedding_matrix = np.random.randn(vocabulary_size, embedding_dim) * 0.01
        self.lstm_weights_ih = np.random.randn(4 * hidden_size, embedding_dim) * 0.01
        self.lstm_weights_hh = np.random.randn(4 * hidden_size, hidden_size) * 0.01
        self.lstm_bias = np.zeros((4 * hidden_size,))
        self.linear_weights = np.random.randn(vocabulary_size, hidden_size) * 0.01
        self.linear_bias = np.zeros((vocabulary_size,))

    def create_vocabulary(self, initial_vocabulary):
        self.word_to_index = {word: i for i, word in enumerate(initial_vocabulary)}
        self.index_to_word = {i: word for word, i in self.word_to_index.items()}

    def sigmoid(self, x):
        return 1 / (1 + np.exp(-np.clip(x, -10, 10)))

    def softmax(self, x):
        e_x = np.exp(x - np.max(x))
        return e_x / (e_x.sum() + 1e-8)

    def lstm_step(self, x, h_prev, c_prev):
        i = self.sigmoid(np.dot(self.lstm_weights_ih[:self.hidden_size], x) + 
                         np.dot(self.lstm_weights_hh[:self.hidden_size], h_prev) + 
                         self.lstm_bias[:self.hidden_size])
        
        f = self.sigmoid(np.dot(self.lstm_weights_ih[self.hidden_size:2*self.hidden_size], x) + 
                         np.dot(self.lstm_weights_hh[self.hidden_size:2*self.hidden_size], h_prev) + 
                         self.lstm_bias[self.hidden_size:2*self.hidden_size])
        
        g = np.tanh(np.dot(self.lstm_weights_ih[2*self.hidden_size:3*self.hidden_size], x) + 
                    np.dot(self.lstm_weights_hh[2*self.hidden_size:3*self.hidden_size], h_prev) + 
                    self.lstm_bias[2*self.hidden_size:3*self.hidden_size])
        
        o = self.sigmoid(np.dot(self.lstm_weights_ih[3*self.hidden_size:], x) + 
                         np.dot(self.lstm_weights_hh[3*self.hidden_size:], h_prev) + 
                         self.lstm_bias[3*self.hidden_size:])

        c = f * c_prev + i * g
        h = o * np.tanh(c)
        
        return h, c

    def train_single_epoch(self, text_data, window_size):
        words = preprocess_text_with_punctuation(text_data)
        if len(words) < window_size + 1:
            raise ValueError("Текст слишком короткий для обучения")

        for word in words:
            if word not in self.word_to_index:
                new_index = len(self.word_to_index)
                self.word_to_index[word] = new_index
                self.index_to_word[new_index] = word
                self.vocabulary_size = len(self.word_to_index)

        indexed_data = [self.word_to_index.get(word, 0) for word in words]
        data_len = len(indexed_data)

        total_loss = 0
        count = 0
        
        for i in range(data_len - window_size):
            input_sequence = indexed_data[i:i+window_size]
            target_word = indexed_data[i+window_size]

            h_prev = np.zeros((self.hidden_size,))
            c_prev = np.zeros((self.hidden_size,))
            
            for j in input_sequence:
                embedding = self.embedding_matrix[j]
                h_prev, c_prev = self.lstm_step(embedding, h_prev, c_prev)

            output = np.dot(self.linear_weights, h_prev) + self.linear_bias
            probs = self.softmax(output)

            loss = -np.log(probs[target_word] + 1e-8)
            total_loss += loss
            count += 1

            d_output = probs.copy()
            d_output[target_word] -= 1

            self.linear_weights -= self.learning_rate * np.outer(d_output, h_prev)
            self.linear_bias -= self.learning_rate * d_output

        return total_loss / count if count > 0 else 0

    def generate_text(self, start_context, length=10, temperature=0.7):
        words = preprocess_text_with_punctuation(start_context)
        if not words:
            start_word = random.choice(list(self.word_to_index.keys()))
            words = [start_word]

        current_words = words[-min(3, len(words)):]
        generated_text = current_words.copy()
        
        h_prev = np.zeros((self.hidden_size,))
        c_prev = np.zeros((self.hidden_size,))

        for word in current_words:
            if word in self.word_to_index:
                index = self.word_to_index[word]
                embedding = self.embedding_matrix[index]
                h_prev, c_prev = self.lstm_step(embedding, h_prev, c_prev)

        for _ in range(length):
            if current_words and current_words[-1] in self.word_to_index:
                last_index = self.word_to_index[current_words[-1]]
            else:
                last_index = random.randint(0, self.vocabulary_size - 1)

            embedding = self.embedding_matrix[last_index]
            h_prev, c_prev = self.lstm_step(embedding, h_prev, c_prev)

            output = np.dot(self.linear_weights, h_prev) + self.linear_bias
            probs = self.softmax(output / temperature)

            next_index = np.random.choice(len(probs), p=probs)
            next_word = self.index_to_word.get(next_index, "?")

            generated_text.append(next_word)
            current_words.append(next_word)
            current_words = current_words[-3:]

        return ' '.join(generated_text)

class NeuralMessengerApp(App):
    def build(self):
        # Создаем менеджер авторизации
        auth_manager = AuthManager()
        
        # Создаем менеджер экранов
        sm = ScreenManager()
        
        # Создаем экраны с правильной передачей параметров
        login_screen = LoginScreen(auth_manager=auth_manager, name='login')
        main_screen = MainScreen(auth_manager=auth_manager, name='main')
        
        # Добавляем экраны в менеджер
        sm.add_widget(login_screen)
        sm.add_widget(main_screen)
        
        # Устанавливаем начальный экран
        sm.current = 'login'
        
        return sm

if __name__ == '__main__':
    NeuralMessengerApp().run()