let cart = JSON.parse(localStorage.getItem("cartly_cart") || "[]");

function formatINR(value) {
  return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(value);
}

function saveCart() {
  localStorage.setItem("cartly_cart", JSON.stringify(cart));
  renderCart();
}

function addToCart(product) {
  const found = cart.find(item => item.id === product.id);
  if (found) found.quantity += 1;
  else cart.push({ id: product.id, name: product.name, image: product.image, price: product.price, quantity: 1 });
  saveCart();
}

function removeFromCart(id) {
  cart = cart.filter(item => item.id !== id);
  saveCart();
}

function renderCart() {
  const count = cart.reduce((sum, item) => sum + item.quantity, 0);
  const total = cart.reduce((sum, item) => sum + item.price * item.quantity, 0);
  document.querySelectorAll("#cart-count").forEach(node => node.textContent = count);
  const list = document.getElementById("cart-items");
  if (list) list.innerHTML = cart.length ? cart.map(item => `<div class="cart-item"><img src="${item.image}"><div><b>${item.name}</b><small>${formatINR(item.price)} · Qty ${item.quantity}</small></div><button onclick="removeFromCart(${item.id})">×</button></div>`).join("") : '<div class="empty">Your cart is empty.</div>';
  const subtotal = document.getElementById("subtotal");
  if (subtotal) subtotal.textContent = formatINR(total);
}

function openCart() {
  document.getElementById("cart-drawer").classList.add("open");
  document.getElementById("overlay").classList.add("open");
}

function closeCart() {
  document.getElementById("cart-drawer").classList.remove("open");
  document.getElementById("overlay").classList.remove("open");
}

renderCart();
