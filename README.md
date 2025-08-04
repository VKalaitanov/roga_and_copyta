## 📌 Запуск проекта

### Создаем проект в IDE и копируем в директорию проект с Git, командой:
```bash
git clone https://github.com/VKalaitanov/roga_and_copyta.git 
````

### Вводим команды для запуска проекта в консоли:
```bash 
cd roga_and_copyta
docker compose up --build -d
docker compose exec app python seed.py  
```

### Копируем ключ с файла .env и вставляем в поле x-api-key, когда будете делать запросы 