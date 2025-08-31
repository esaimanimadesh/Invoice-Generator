// -------------------- Add Product Dynamically --------------------
document.getElementById('addProductBtn').addEventListener('click', () => {
    const container = document.getElementById('productContainer');
    const row = document.createElement('div');
    row.classList.add('productRow');

    row.innerHTML = `
        <input type="text" placeholder="Product Name" class="productName" required>
        <input type="number" placeholder="Quantity" class="productQty" min="1" required>
        <input type="number" placeholder="Price" class="productPrice" min="0" required>
        <button type="button" class="removeBtn">Remove</button>
        <hr>
    `;
    container.appendChild(row);

    // Remove event
    row.querySelector('.removeBtn').addEventListener('click', () => {
        row.remove();
    });
});

// -------------------- Remove Product from initial row --------------------
function removeProduct(btn) {
    btn.parentElement.remove();
}

// -------------------- Handle Form Submit --------------------
document.getElementById('invoiceForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    // Collect customer info
    const customer = {
        name: document.getElementById('customerName').value.trim(),
        email: document.getElementById('customerEmail').value.trim(),
        phone: document.getElementById('customerPhone').value.trim(),
        address: document.getElementById('customerAddress').value.trim()
    };

    // Collect products
    const products = [];
    const productRows = document.querySelectorAll('.productRow');

    productRows.forEach(row => {
        const name = row.querySelector('.productName').value.trim();
        const qty = parseInt(row.querySelector('.productQty').value);
        const price = parseFloat(row.querySelector('.productPrice').value);

        if(name && !isNaN(qty) && !isNaN(price) && qty > 0 && price >= 0){
            products.push({ name, quantity: qty, price });
        }
    });

    if(products.length === 0){
        alert("Add at least one product!");
        return;
    }

    try {
        // Send data to backend
        const response = await fetch('http://127.0.0.1:5000/generate_invoice', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ customer, products })
        });

        const result = await response.json();

        if(response.ok){
            alert(result.message);

            // -------------------- Auto-download PDF --------------------
            const link = document.createElement('a');
            link.href = `http://127.0.0.1:5000/download_invoice/${result.invoice_number}`;
            link.target = "_blank"; // Ensures it opens for download
            link.download = `${result.invoice_number}.pdf`;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);

        } else {
            alert("Error: " + result.message);
        }

    } catch (err) {
        console.error(err);
        alert("Error generating invoice!");
    }
});
