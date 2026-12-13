---
name: spring-boot
description: "Build and check Spring Boot HTTP endpoints with explicit status codes and isolated JVM examples. Use for Java web backends."
category: backend
tags: [spring-boot, java, kotlin, rest, dependency-injection, jvm, backend]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-09-29
updated: 2026-12-13
author: ssrjkk
---
# Spring Boot

> Build a small HTTP service and replay its contract locally.

## Quick Start
This lab uses Spring MVC only. Adding Spring Data JPA would require a datasource and related configuration; don't select it for a no-storage starting point.

```bash
java -version                       # JDK 21 for this lab
mvn -version                        # Maven 3.9.x
mkdir -p stock-lab/src/main/java/example
cd stock-lab
```

## When to Use
- Start with a working example of server-side routing.
- Check JSON shape and HTTP statuses together as a contract.
- Verify the basic request path before adding external storage or authentication.

## Best Practices
- Keep controllers small, return DTOs, and add constructor injection when dependencies are needed.
- Use Bean Validation for request models and document error mappings. A 422 mapping usually requires an explicit decision, not just @Valid.
- Don't expose stack traces or assume test-only startup verifies transactions, security, readiness or proxy settings.

## Dependencies
Use current patches of the selected stable release line. Keep dependency installation and compilation separate from the HTTP contract check.

## Examples
Add or replace these files **in the new disposable project**. Then start the service in the first terminal.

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

## Step-by-Step
1. Create an isolated practice project.
2. Define the route, success response, input boundary, and error statuses.
3. Add only the dependencies the example needs.
4. Start the service on loopback. Compare response bodies and status codes.
5. Stop the server with Ctrl+C. Validate access, state, resources, and deployment separately for a real service.

## Validation
Use a second terminal while the app is running. The first two requests should print 200 and JSON; the next two should print 400 and 404 respectively.

```bash
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5082/health
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5082/api/stock/demo
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5082/api/stock/abcdefghijklmnopqrstuvwxyz
curl -sS -w '\n%{http_code}\n' http://127.0.0.1:5082/api/stock/missing
```

This is a local HTTP contract check only. It doesn't test database migrations, authentication or production deployment.

## Troubleshooting
If Maven is running with only a JRE, select a JDK in JAVA_HOME. If startup expects SQL configuration, check whether a JPA or JDBC starter was added by mistake.

Use MVC slice tests when you only need controller contracts; use a full app test with real dependencies for wiring and integration behavior. Exercise transactions against the selected database.

[Spring Boot requirements](https://docs.spring.io/spring-boot/system-requirements.html) · [Spring MVC controllers](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller.html) · [Testing Spring Boot](https://docs.spring.io/spring-boot/reference/testing/spring-boot-applications.html)
