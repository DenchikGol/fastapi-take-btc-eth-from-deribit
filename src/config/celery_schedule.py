from celery.schedules import crontab

beat_schedule = {
    "fetch-btc-every-minute": {
        "task": "src.apps.deribit.tasks.fetch_index_price",
        "schedule": crontab(minute="*"),
        "args": ("btc_usd",),
    },
    "fetch-eth-every-minute": {
        "task": "src.apps.deribit.tasks.fetch_index_price",
        "schedule": crontab(minute="*"),
        "args": ("eth_usd",),
    },
}
