Архивация doc.md в ту же директорию:
```
tar -czf /home/uwu_chelik/helperbl/agents-rules/doc.tar.gz \
  -C /home/uwu_chelik/helperbl/agents-rules doc.md
```
Разархивация туда же:
```
tar -xzf /home/uwu_chelik/helperbl/agents-rules/doc.tar.gz \
  -C /home/uwu_chelik/helperbl/agents-rules
```

Если вы уже в ~/helperbl/agents-rules, достаточно относительных путей:
```
tar -czf doc.tar.gz doc.md
```

Разархивировать сюда же:
```
tar -xzf doc.tar.gz
```

Учтите: при распаковке существующий doc.md будет перезаписан.