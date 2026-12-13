---
name: spring-boot
description: "Build and check Spring Boot HTTP endpoints with explicit status codes and isolated JVM examples. Use for Java web backends."
category: backend
tags: [spring-boot, backend, russian]
models: [sonnet, opus]
version: "1.1"
language: ru
original: spring-boot
author: ssrjkk
---
# Spring Boot

> Соберите небольшой HTTP-сервис и проверьте его контракт локально.

## Быстрый старт
Здесь используется только Spring MVC. Spring Data JPA потребовал бы источник данных и настройки, поэтому для примера без хранилища его не добавляем.

```bash
java -version                       # JDK 21 for this lab
mvn -version                        # Maven 3.9.x
mkdir -p stock-lab/src/main/java/example
cd stock-lab
```

## Когда использовать
- Нужен работающий пример серверной маршрутизации.
- Нужно проверять форму JSON и HTTP-коды как единый контракт.
- Прежде чем подключать внешнее хранилище или аутентификацию, нужно проверить базовый путь запроса.

## Лучшие практики
- Держите контроллеры небольшими, возвращайте DTO и внедряйте зависимости через конструктор, когда они нужны.
- Проверяйте модели запроса через Bean Validation и фиксируйте коды отказов. Одно только @Valid не настраивает произвольный ответ 422.
- Не раскрывайте стек. Успешный локальный запуск не доказывает, что настроены транзакции, защита, готовность и прокси.

## Зависимости
Используйте актуальные исправления выбранной стабильной ветки. Установку зависимостей и компиляцию отделяйте от проверки HTTP-контракта.

## Примеры
Создайте или замените перечисленные файлы **в новом учебном проекте**. Затем запустите сервис в первом терминале.

`pom.xml`

```xml
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>4.2.0</version>
    <relativePath/>
  </parent>
  <groupId>example</groupId>
  <artifactId>stock-lab</artifactId>
  <version>1.0.0</version>
  <properties><java.version>21</java.version></properties>
  <dependencies>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-starter-webmvc</artifactId>
    </dependency>
  </dependencies>
  <build>
    <plugins>
      <plugin>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-maven-plugin</artifactId>
      </plugin>
    </plugins>
  </build>
</project>
```

`src/main/java/example/StockLab.java`

```java
package example;

import java.util.Map;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;

@SpringBootApplication
@RestController
public class StockLab {
    public static void main(String[] args) {
        SpringApplication.run(StockLab.class, args);
    }

    @GetMapping("/health")
    Map<String, String> health() {
        return Map.of("status", "ok");
    }

    @GetMapping("/api/stock/{sku}")
    ResponseEntity<Map<String, Object>> stock(@PathVariable("sku") String sku) {
        if (sku.length() > 20) {
            return ResponseEntity.badRequest().body(Map.of("error", "invalid_sku"));
        }
        if (!sku.equals("demo")) {
            return ResponseEntity.status(404).body(Map.of("error", "not_found"));
        }
        return ResponseEntity.ok(Map.of("sku", sku, "available", 3));
    }
}
```

```bash
mvn -q package && java -jar target/stock-lab-1.0.0.jar --server.address=127.0.0.1 --server.port=5082
```

## Пошаговый процесс
1. Создайте отдельный учебный проект.
2. Определите маршруты, успешный ответ, границу ввода и статусы ошибок.
3. Добавьте только необходимые зависимости.
4. Запустите сервис на loopback. Сверьте тело и статус ответа.
5. Остановите сервер командой Ctrl+C. Для реального сервиса отдельно проверяйте права, состояние, ресурсы и развёртывание.

## Валидация
Пока приложение работает, откройте второй терминал. Первые два запроса должны вернуть код 200 и JSON, следующие два — 400 и 404 соответственно.

```bash
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5082/health
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5082/api/stock/demo
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5082/api/stock/abcdefghijklmnopqrstuvwxyz
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5082/api/stock/missing
```

Это проверка локального HTTP-контракта. Она не проверяет миграции, аутентификацию или продакшен-деплой.

## Устранение неполадок
Если Maven запускается с JRE, укажите JDK в JAVA_HOME. Если приложение требует настройки SQL, проверьте, не добавили ли случайно стартер JPA или JDBC.

Для контракта контроллера проверяйте MVC-слой отдельно, а сборку приложения и интеграции — полным тестом с нужными зависимостями. Транзакции проверяйте на выбранной БД.

[Spring Boot requirements](https://docs.spring.io/spring-boot/system-requirements.html) · [Spring MVC controllers](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller.html) · [Testing Spring Boot](https://docs.spring.io/spring-boot/reference/testing/spring-boot-applications.html)
