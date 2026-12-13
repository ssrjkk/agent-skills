# Карта 16: Kubernetes-операторы и портал Backstage

Оператор сверяет желаемое и наблюдаемое состояние; портал даёт разработчикам точку входа и видимость владельцев. Одно не заменяет другое.

## 1. Контроллер и жизненный цикл

CRD описывает тип ресурса, CR является его экземпляром. Контроллер читает текущее состояние и повторно согласует его: события могут приходить несколько раз или объединяться. Пишите изменения только при отличии; выделяйте состояния ожидания и ошибки. Различайте условия состояния (`status.conditions`) и требуемую конфигурацию (`spec`).

- Ссылка владельца ведёт на **экземпляр ресурса** с его UID, а не на CRD. Проверяйте границы namespace и не присваивайте владельца чужим объектам. Не удаляйте саму CRD для очистки одного экземпляра.
- Finalizer нужен там, где удаление требует отдельной операции. Обрабатывайте её повторно и убирайте finalizer после подтверждения. Терминальные и повторяемые ошибки требуют разных действий.
- Ошибка, запланированный повтор и завершённая сверка имеют разные контракты; не оценивайте по вымышленной постоянной задержке.

## 2. Локальная проверка решения перед интеграцией с API

Сохраните `plan.go`, выполните `go run plan.go`. Этот пример без зависимостей сверяет только число реплик; Kubernetes API, RBAC, status и конкурентные изменения не тестируются.

```go
package main

import "fmt"

func plan(desired int, observed *int) string {
	if desired < 0 {
		return "invalid"
	}
	if observed == nil {
		return "create"
	}
	if *observed != desired {
		return "update"
	}
	return "noop"
}

func main() {
	observed := 1
	if plan(2, nil) != "create" || plan(2, &observed) != "update" {
		panic("unexpected create or update plan")
	}
	observed = 2
	if plan(2, &observed) != "noop" || plan(-1, nil) != "invalid" {
		panic("unexpected replay or invalid input")
	}
	fmt.Println("Reconcile decisions OK")
}
```

Результат `Reconcile decisions OK`. Применённое состояние моделируется присваиванием, поэтому повтор не выдаёт обновление. Уберите сравнение с текущим состоянием и проверьте, что отрицательный прогон падает.

## 3. Backstage: каталог, шаблоны, документация

- **Software Catalog:** зарегистрируйте дескриптор компонента, владельца и lifecycle. Каталог не подтверждает, что сервис здоров или владельцу выданы права.
- **Software Templates:** определяйте действия явно. Публикация репозиториев, провижининг и GitOps требуют настроенных интеграций, ограничений доступа и согласованных условий. Для упражнения сделайте только локальный preview и не подключайте настоящие интеграции.
- **TechDocs:** отдельно выберите схему сборки и публикации; импорт каталога сам собой не запускает MkDocs. Согласуйте разрешения на чтение и проверяйте ссылки.

[Kubebuilder: наблюдение за ресурсами](https://book.kubebuilder.io/reference/watching-resources) · [Kubernetes: владельцы и зависимости](https://kubernetes.io/docs/concepts/overview/working-with-objects/owners-dependents/) · [Backstage: дескрипторы каталога](https://backstage.io/docs/features/software-catalog/descriptor-format/) · [Backstage: шаблоны](https://backstage.io/docs/features/software-templates/) · [Backstage: TechDocs](https://backstage.io/docs/features/techdocs/)
