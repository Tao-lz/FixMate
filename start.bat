@echo off
chcp 65001 >nul
title FixMate - 设备售后知识平台

echo 正在启动后端 (http://localhost:8000) ...
start "FixMate Backend" cmd /k "cd /d %~dp0backend && python run.py"

echo 正在启动前端 (http://localhost:5173) ...
start "FixMate Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo 两个服务已在独立窗口启动，关闭对应窗口即可停止服务。
