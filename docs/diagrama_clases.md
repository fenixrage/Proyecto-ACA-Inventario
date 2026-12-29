# Diagrama de clases UML

```mermaid
classDiagram
    class InventoryItem {
        <<abstract>>
        -int id
        -str name
        -str sku
        -str category
        -float price
        -int quantity
        -int min_stock
        +stock_status()* str
        +to_record() dict
    }
    class StandardProduct {
        +stock_status() str
    }
    class PerishableProduct {
        -str expiration_date
        +stock_status() str
    }
    class ProductRepositoryProtocol {
        <<Protocol>>
        +add(product) int
        +update(product) None
        +delete(product_id) None
        +list_all(search, low_stock_only) list
        +adjust_stock(...) int
    }
    class ProductRepository {
        -DatabaseManager database
        +add(product) int
        +update(product) None
        +delete(product_id) None
        +list_all(search, low_stock_only) list
        +adjust_stock(...) int
    }
    class InventoryService {
        -ProductRepositoryProtocol repository
        +create_product(data) int
        +update_product(id, data) None
        +delete_product(id) None
        +list_products(search, low_stock_only) list
        +adjust_stock(...) int
    }
    class DatabaseManager {
        -Path db_path
        +connection() Connection
        +initialize() None
    }
    class InventoryApp {
        -InventoryService service
        +refresh_all() None
    }
    InventoryItem <|-- StandardProduct
    InventoryItem <|-- PerishableProduct
    ProductRepository ..|> ProductRepositoryProtocol
    InventoryService --> ProductRepositoryProtocol : depende del contrato
    ProductRepository --> DatabaseManager
    InventoryApp --> InventoryService
```

## Relaciones principales

- `InventoryItem` abstrae atributos y comportamiento común.
- `StandardProduct` y `PerishableProduct` heredan de `InventoryItem` y redefinen `stock_status()` (polimorfismo).
- `ProductRepository` implementa estructuralmente `ProductRepositoryProtocol`.
- `InventoryService` depende del protocolo y no de una clase concreta de persistencia.
- `InventoryApp` solicita operaciones al servicio; no ejecuta SQL directamente.
