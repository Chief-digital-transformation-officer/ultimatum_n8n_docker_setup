import time
import math
import json
import pandas as pd
import numpy as np
from typing import Dict, Any, List


class BenchmarkService:
    """Сервис для тестирования производительности микросервиса"""

    def __init__(self):
        # Имитируем тяжелую инициализацию
        self.heavy_data = list(range(10000))
        self.df = pd.DataFrame({
            'A': np.random.randn(1000),
            'B': np.random.randn(1000)
        })

    def run_full_benchmark(self, iterations: int = 1000) -> Dict[str, Any]:
        """Главная функция - запускает все тесты и возвращает сводку"""
        start_time = time.time()

        results = {
            "total_start_time": time.time(),
            "tests": {}
        }

        # Тест 1: Простой расчет
        test1_start = time.time()
        simple_results = []
        for i in range(iterations):
            result = self.simple_calculation()
            simple_results.append(result)
        test1_time = (time.time() - test1_start) * 1000

        results["tests"]["simple_calculation"] = {
            "iterations": iterations,
            "total_time_ms": round(test1_time, 3),
            "avg_time_per_iteration": round(test1_time / iterations, 3),
            "individual_results": simple_results
        }

        # Тест 2: Тяжелый расчет
        test2_start = time.time()
        heavy_results = []
        for i in range(iterations):
            result = self.heavy_calculation()
            heavy_results.append(result)
        test2_time = (time.time() - test2_start) * 1000

        results["tests"]["heavy_calculation"] = {
            "iterations": iterations,
            "total_time_ms": round(test2_time, 3),
            "avg_time_per_iteration": round(test2_time / iterations, 3),
            "individual_results": heavy_results
        }

        # Тест 3: Многократные вызовы
        test3_start = time.time()
        multiple_result = self.multiple_requests(iterations)
        test3_time = (time.time() - test3_start) * 1000

        results["tests"]["multiple_requests"] = {
            "iterations": iterations,
            "total_time_ms": round(test3_time, 3),
            "details": multiple_result
        }

        # Тест 4: Память-интенсивные операции
        test4_start = time.time()
        memory_results = []
        for i in range(iterations):
            result = self.memory_intensive(500)  # меньший размер для скорости
            memory_results.append(result)
        test4_time = (time.time() - test4_start) * 1000

        results["tests"]["memory_intensive"] = {
            "iterations": iterations,
            "total_time_ms": round(test4_time, 3),
            "avg_time_per_iteration": round(test4_time / iterations, 3),
            "individual_results": memory_results
        }

        # Итоговая статистика
        total_time = (time.time() - start_time) * 1000
        results["summary"] = {
            "total_execution_time_ms": round(total_time, 3),
            "total_iterations": iterations * 4,  # 4 теста по iterations раз
            "avg_time_per_test_ms": round(total_time / 4, 3),
            "timestamp": time.time()
        }

        return results

    def simple_calculation(self) -> Dict[str, Any]:
        """Простой расчет - проверка базовой скорости"""
        start_time = time.time()

        # Легкие вычисления
        result = sum(range(1000))

        execution_time = (time.time() - start_time) * 1000  # мс
        return {
            "result": result,
            "execution_time_ms": round(execution_time, 3),
            "operation": "simple_sum"
        }

    def heavy_calculation(self) -> Dict[str, Any]:
        """Тяжелые вычисления - проверка с pandas/numpy"""
        start_time = time.time()

        # Тяжелые операции с pandas/numpy
        result = {
            "mean_A": float(self.df['A'].mean()),
            "mean_B": float(self.df['B'].mean()),
            "correlation": float(self.df.corr().iloc[0, 1]),
            "sum_heavy": sum(x * 2 for x in self.heavy_data)
        }

        execution_time = (time.time() - start_time) * 1000
        return {
            "result": result,
            "execution_time_ms": round(execution_time, 3),
            "operation": "heavy_pandas_operations"
        }

    def multiple_requests(self, count: int = 10) -> Dict[str, Any]:
        """Многократные вызовы для проверки стабильности"""
        start_time = time.time()
        results = []

        for i in range(count):
            iteration_start = time.time()
            # Какое-то вычисление
            result = math.sqrt(i * 1000) + math.log(i + 1)
            iteration_time = (time.time() - iteration_start) * 1000

            results.append({
                "iteration": i,
                "result": result,
                "iteration_time_ms": round(iteration_time, 3)
            })

        total_time = (time.time() - start_time) * 1000
        return {
            "iterations": results,
            "total_time_ms": round(total_time, 3),
            "avg_time_per_iteration": round(total_time / count, 3),
            "operation": f"multiple_requests_{count}"
        }

    def memory_intensive(self, size: int = 1000) -> Dict[str, Any]:
        """Память-интенсивная операция"""
        start_time = time.time()

        # Создаем большую структуру данных
        large_list = [{"id": i, "data": f"item_{i}" * 10} for i in range(size)]
        processed = [item for item in large_list if item["id"] % 2 == 0]

        execution_time = (time.time() - start_time) * 1000
        return {
            "original_size": len(large_list),
            "processed_size": len(processed),
            "execution_time_ms": round(execution_time, 20),
            "operation": f"memory_operations_{size}"
        }


# Тестовый код для проверки
if __name__ == "__main__":
    service = BenchmarkService()

    print("=== ПОЛНЫЙ ТЕСТ ПРОИЗВОДИТЕЛЬНОСТИ МИКРОСЕРВИСА ===")
    results = service.run_full_benchmark(iterations=1000)

    print(json.dumps(results, indent=2, ensure_ascii=False))