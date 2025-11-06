function calculateTotal(items) {
    let total = 0;
    for (let i = 0; i < items.length; i++) {
        total += items[i].price;
    }
    return total;
}

class ShoppingCart {
    constructor() {
        this.items = [];
    }
    
    addItem(item) {
        this.items.push(item);
    }
    
    getTotal() {
        return calculateTotal(this.items);
    }
}

// Usage example
const cart = new ShoppingCart();
cart.addItem({ name: "Apple", price: 1.50 });
cart.addItem({ name: "Banana", price: 0.75 });
console.log("Total:", cart.getTotal());
