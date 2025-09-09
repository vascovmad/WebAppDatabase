import { useEffect, useState } from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";

function ItemsPage() {
  const [items, setItems] = useState([]);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/items/")
      .then((res) => res.json())
      .then((data) => {
        console.log("Fetched data from backend:", data);
        setItems(data);
      })
      .catch((err) => {
        console.error("Fetch error:", err);
      });
  }, []);

  return (
    <div>
      <h1>Items</h1>
      <ul>
        {items.length === 0 && <p>No items found.</p>}
        {items.map((item) => (
          <li key={item.id}>
            <strong>{item.name}</strong>: {item.description} (${item.price})
          </li>
        ))}
      </ul>
    </div>
  );
}

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/dashboard" element={<Dashboard />} />
      </Routes>
    </Router>
  );
}

export default App;

