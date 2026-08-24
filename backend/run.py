import uvicorn 
if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",# 告诉uvicorn去哪里找fastapi实例
        host="0.0.0.0",# 监听所有IP地址
        port=8000,# 监听端口
        reload=True,# 开启热加载模式
    )    
