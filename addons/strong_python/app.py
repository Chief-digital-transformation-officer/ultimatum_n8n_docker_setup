from fastapi import FastAPI, HTTPException, Path, Body, Depends
import uvicorn
import logging
import time
import os

from core.service_manager import ServiceManager, ServiceNotFoundError
from core.responses import SuccessResponse

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

HOST = os.getenv("HOST", "0.0.0.0")  # если HOST не указан, будет 0.0.0.0
PORT = int(os.getenv("PORT", "8000"))  # если PORT не указан, будет 8000

# Инициализация приложения
app = FastAPI(
    title="Микросервис для выполнения Python скриптов",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Инициализация менеджера сервисов
service_manager = ServiceManager()

# Dependency Injection
def get_service_manager() -> ServiceManager:
    return service_manager


@app.post("/execute/{service}/{method}", response_model=SuccessResponse, tags=["Вызов скрипта"])
async def execute_service(
        service: str = Path(..., description="Сервис"),
        method: str = Path(..., description="Метод"),
        params: dict = Body(default={}),
        sm: ServiceManager = Depends(get_service_manager)
):
    start_time = time.time()

    try:
        # Проверяем сервис и метод
        service_obj = sm.get_service(service)
        if method not in sm.get_service_methods(service):
            raise HTTPException(400, f"Метод {method} не найден")

        # Выполняем
        result = getattr(service_obj, method)(**params)

        return SuccessResponse(
            success=True,
            service=service,
            method=method,
            result=result,
            execution_time=round(time.time() - start_time, 3)
        )

    except ServiceNotFoundError as e:
        raise HTTPException(404, f"Сервис не найден: {service}")
    except Exception as e:
        logger.error(f"Ошибка в {service}.{method}: {e}")
        raise HTTPException(500, f"Ошибка выполнения: {str(e)}")

@app.get("/services", tags=["Информационные ручки"])
async def list_services(sm: ServiceManager = Depends(get_service_manager)):
    """Список всех сервисов с методами"""
    return {
        "total_services": len(sm.services),
        "services": {
            name: {
                "methods": sm.get_service_methods(name),
                "class_name": sm.get_service(name).__class__.__name__,
                "description": getattr(sm.get_service(name), '__doc__', 'No description')
            }
            for name in sm.list_services()
        }
    }


@app.get("/health", tags=["Информационные ручки"])
async def health_check(sm: ServiceManager = Depends(get_service_manager)):
    """Health check с проверкой всех сервисов"""
    services_status = {}
    for service_name in sm.list_services():
        try:
            methods = sm.get_service_methods(service_name)
            services_status[service_name] = {
                "status": "healthy",
                "methods_count": len(methods)
            }
        except Exception as e:
            services_status[service_name] = {
                "status": "unhealthy",
                "error": str(e)
            }

    overall_status = "healthy" if all(s["status"] == "healthy" for s in services_status.values()) else "degraded"

    return {
        "status": overall_status,
        "timestamp": time.time(),
        "services": services_status
    }

#
# @app.post("/services/reload")
# async def reload_services(sm: ServiceManager = Depends(get_service_manager)):
#     """Перезагрузка сервисов (при добавлении новых файлов или правке старых)"""
#     result = sm.reload_services()
#     return {
#         "message": "Services reloaded successfully",
#         "result": result
#     }


if __name__ == "__main__":
    uvicorn.run(
        app,
        host=HOST,
        port=PORT,
        log_level="info"
    )