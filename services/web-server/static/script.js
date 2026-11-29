const products = document.getElementById("products");
const purchases = document.getElementById("purchases");
const status = document.getElementById("status");

function formatPrice(agorot) {
    return `₪${(agorot / 100).toFixed(2)}`;
}

async function request(path, options = {}) {
    const response = await fetch(path, options);

    if (!response.ok) {
        throw new Error(`Request failed: ${response.status}`);
    }

    return response.json();
}

async function loadProducts() {
    try {
        const items = await request("/api/items");

        products.replaceChildren();

        for (const item of items) {
            const card = document.createElement("div");
            card.className = "product";

            const name = document.createElement("h3");
            name.textContent = item.item_name;

            const price = document.createElement("p");
            price.textContent = formatPrice(item.unit_price_agorot);

            const quantity = document.createElement("input");
            quantity.type = "number";
            quantity.min = 1;
            quantity.max = 100;
            quantity.value = 1;

            const button = document.createElement("button");
            button.textContent = "Buy";

            button.addEventListener("click", async () => {
                button.disabled = true;

                try {
                    await buyItem(item.item_id, Number(quantity.value));
                } finally {
                    button.disabled = false;
                }
            });

            card.append(name, price, quantity, button);
            products.appendChild(card);
        }
    } catch {
        status.textContent = "Could not load products.";
    }
}

async function buyItem(itemId, quantity) {
    try {
        await request("/api/buy", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                item_id: itemId,
                quantity: quantity
            })
        });

        status.textContent = "Purchase accepted. Processing asynchronously.";
    } catch {
        status.textContent = "Purchase could not be confirmed.";
    }
}

async function loadPurchases() {
    try {
        const items = await request("/api/purchases");

        purchases.replaceChildren();

        for (const item of items) {
            const row = document.createElement("tr");

            const values = [
                item.item_name,
                item.quantity,
                formatPrice(item.unit_price_agorot * item.quantity),
                new Date(item.created_at).toLocaleString()
            ];

            for (const value of values) {
                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);
            }

            purchases.appendChild(row);
        }
    } catch {
        status.textContent = "Could not load purchase history.";
    }
}

document.getElementById("refresh")
    .addEventListener("click", loadPurchases);

loadProducts();
loadPurchases();