type ProjectName = str

PROJECT_HANGMAN: ProjectName = "hangman"
PROJECT_SIMULATION: ProjectName = "simulation"
PROJECT_CURRENCY_EXCHANGE: ProjectName = "currency-exchange"
PROJECT_TENNIS_SCOREBOARD: ProjectName = "tennis-scoreboard"
PROJECT_WEATHER_VIEWER: ProjectName = "weather-viewer"
PROJECT_CLOUD_FILE_STORAGE: ProjectName = "cloud-file-storage"
PROJECT_TASK_TRACKER: ProjectName = "task-tracker"

PROJECT_NAMES: list[ProjectName] = [
    PROJECT_HANGMAN,
    PROJECT_SIMULATION,
    PROJECT_CURRENCY_EXCHANGE,
    PROJECT_TENNIS_SCOREBOARD,
    PROJECT_WEATHER_VIEWER,
    PROJECT_CLOUD_FILE_STORAGE,
    PROJECT_TASK_TRACKER,
]


PROJECT_HANGMAN_RUSSIAN: ProjectName = "виселица"
PROJECT_SIMULATION_RUSSIAN: ProjectName = "симуляция"
PROJECT_CURRENCY_EXCHANGE_RUSSIAN: ProjectName = "обмен валют"
PROJECT_TENNIS_SCOREBOARD_RUSSIAN: ProjectName = "теннисное табло"
PROJECT_WEATHER_VIEWER_RUSSIAN: ProjectName = "погода"
PROJECT_CLOUD_FILE_STORAGE_RUSSIAN: ProjectName = "облачное хранилище файлов"
PROJECT_TASK_TRACKER_RUSSIAN: ProjectName = "планировщик задач"

PROJECT_NAMES_RUSSIAN: list[ProjectName] = [
    PROJECT_HANGMAN_RUSSIAN,
    PROJECT_SIMULATION_RUSSIAN,
    PROJECT_CURRENCY_EXCHANGE_RUSSIAN,
    PROJECT_TENNIS_SCOREBOARD_RUSSIAN,
    PROJECT_WEATHER_VIEWER_RUSSIAN,
    PROJECT_CLOUD_FILE_STORAGE_RUSSIAN,
    PROJECT_TASK_TRACKER_RUSSIAN,
]

PROJECT_RUSSIAN_NAMES: dict[ProjectName, str] = {
    PROJECT_HANGMAN: "Виселица",
    PROJECT_SIMULATION: "Симуляция",
    PROJECT_CURRENCY_EXCHANGE: "Обмен валют",
    PROJECT_TENNIS_SCOREBOARD: "Теннисное табло",
    PROJECT_WEATHER_VIEWER: "Погода",
    PROJECT_CLOUD_FILE_STORAGE: "Облачное хранилище файлов",
    PROJECT_TASK_TRACKER: "Планировщик задач",
    "other": "Другое",
}
