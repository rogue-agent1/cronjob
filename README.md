# cronjob
Crontab manager: list, add, remove, enable/disable, backup/restore.
```bash
python cronjob.py list
python cronjob.py add "0 9 * * *" "python script.py" -c "Morning task"
python cronjob.py disable 2
python cronjob.py remove 1
python cronjob.py backup -o cron.bak
```
## Zero dependencies. Python 3.6+.
