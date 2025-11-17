import importlib
import inspect
import os
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class ServiceManager:
    def __init__(self, services_path: str = "services"):
        self.services: Dict[str, Any] = {}
        self.services_path = services_path
        self._load_services()
    
    def _load_services(self) -> None:
        """Автоматически загружает все сервисы из указанной папки"""
        if not os.path.exists(self.services_path):
            logger.warning(f"Папка сервисов {self.services_path} не найдена. Создаю...")
            os.makedirs(self.services_path, exist_ok=True)
            return
        
        service_files = self._discover_service_files()
        logger.info(f"Найдено {len(service_files)} файлов сервисов: {service_files}")
        
        for module_name in service_files:
            self._load_single_service(module_name)
    
    def _discover_service_files(self) -> List[str]:
        """Обнаруживает все Python файлы в папке сервисов"""
        return [
            f[:-3] for f in os.listdir(self.services_path) 
            if (f.endswith('.py') and 
                f != '__init__.py' and 
                not f.startswith('_') and
                not f.startswith('test_'))
        ]
    
    def _load_single_service(self, module_name: str) -> bool:
        """Загружает один сервис по имени модуля"""
        try:
            module = importlib.import_module(f'{self.services_path}.{module_name}')
            
            # Ищем классы в модуле (игнорируем импортированные)
            service_class = self._find_service_class(module, module_name)
            if service_class:
                service_instance = service_class()
                self.services[module_name] = service_instance
                logger.info(f"✅ Загружен сервис: {module_name} -> {service_class.__name__}")
                return True
                
        except Exception as e:
            logger.error(f"❌ Ошибка загрузки сервиса {module_name}: {e}")
        
        return False
    
    def _find_service_class(self, module, module_name: str) -> Optional[type]:
        """Находит подходящий класс сервиса в модуле"""
        for name, obj in inspect.getmembers(module):
            if (inspect.isclass(obj) and 
                not name.startswith('_') and
                obj.__module__ == module.__name__):
                return obj
        return None
    
    def get_service(self, service_name: str) -> Any:
        """Возвращает экземпляр сервиса по имени"""
        service = self.services.get(service_name)
        if not service:
            raise ServiceNotFoundError(f"Сервис '{service_name}' не найден")
        return service
    
    def list_services(self) -> List[str]:
        """Возвращает список всех загруженных сервисов"""
        return list(self.services.keys())
    
    def get_service_methods(self, service_name: str) -> List[str]:
        """Возвращает список методов сервиса"""
        service = self.get_service(service_name)
        return [
            method_name for method_name in dir(service)
            if (not method_name.startswith('_') and 
                callable(getattr(service, method_name)))
        ]
    
    def reload_services(self) -> Dict[str, Any]:
        """Перезагружает все сервисы и возвращает результат"""
        old_services = self.services.copy()
        self.services.clear()
        self._load_services()
        
        loaded = list(self.services.keys())
        removed = [s for s in old_services if s not in self.services]
        
        logger.info(f"🔄 Перезагружены сервисы. Загружено: {loaded}, Удалено: {removed}")
        
        return {
            "loaded": loaded,
            "removed": removed,
            "total": len(loaded)
        }

class ServiceNotFoundError(Exception):
    """Исключение когда сервис не найден"""
    pass