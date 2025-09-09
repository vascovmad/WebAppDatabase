import React, { useEffect, useState } from "react";
import axios from "axios";

function Dashboard() {
  const [items, setItems] = useState([]);
  const [newItem, setNewItem] = useState({
    name: "",
    description: "",
    quantity: 1,
    cad_file: null,
    cam_file: null,
  });

  const fetchItems = async () => {
    const token = localStorage.getItem("token");
    const res = await axios.get("http://localhost:8000/items/", {
      headers: { Authorization: `Bearer ${token}` },
    });
    setItems(res.data);
  };

  useEffect(() => {
    fetchItems();
  }, []);

  const handleAddItem = async (e) => {
    e.preventDefault();
    const token = localStorage.getItem("token");

    const formData = new FormData();
    formData.append("name", newItem.name);
    formData.append("description", newItem.description);
    formData.append("quantity", newItem.quantity);
    formData.append("cad_file", newItem.cad_file);
    formData.append("cam_file", newItem.cam_file);

    try {
      await axios.post("http://localhost:8000/items/", formData, {
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "multipart/form-data",
        },
      });
      setNewItem({
        name: "",
        description: "",
        quantity: 1,
        cad_file: null,
        cam_file: null,
      });
      fetchItems();
    } catch (err) {
      console.error("Erro ao adicionar item:", err);
    }
  };

  const handleDeleteItem = async (id) => {
    const token = localStorage.getItem("token");
    try {
      await axios.delete(`http://localhost:8000/items/${id}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      fetchItems();
    } catch (err) {
      console.error("Erro ao remover item:", err);
    }
  };

  return (
    <div style={{ padding: "2rem" }}>
      <h1 style={{ textAlign: "center", fontSize: "1.8rem", marginBottom: "2rem" }}>
        Inventário | Laboratório de Mecânica | Academia Militar
      </h1>

      <form
        onSubmit={handleAddItem}
        style={{
          display: "flex",
          justifyContent: "center",
          flexWrap: "wrap",
          gap: "10px",
          marginBottom: "2rem",
        }}
      >
        <input
          type="text"
          placeholder="Nome"
          value={newItem.name}
          onChange={(e) => setNewItem({ ...newItem, name: e.target.value })}
          required
        />
        <input
          type="text"
          placeholder="Descrição"
          value={newItem.description}
          maxLength={100}
          onChange={(e) => setNewItem({ ...newItem, description: e.target.value })}
          required
        />
        <input
          type="number"
          min="1"
          placeholder="Quantidade"
          value={newItem.quantity}
          onChange={(e) => setNewItem({ ...newItem, quantity: Number(e.target.value) })}
          required
        />
        <label style={{ border: "1px solid gray", padding: "6px", cursor: "pointer" }}>
          Adicionar .CAD
          <input
            type="file"
            accept=".cad"
            onChange={(e) => setNewItem({ ...newItem, cad_file: e.target.files[0] })}
            style={{ display: "none" }}
            required
          />
        </label>
        <label style={{ border: "1px solid gray", padding: "6px", cursor: "pointer" }}>
          Adicionar .CAM
          <input
            type="file"
            accept=".cam"
            onChange={(e) => setNewItem({ ...newItem, cam_file: e.target.files[0] })}
            style={{ display: "none" }}
            required
          />
        </label>
        <button
          type="submit"
          style={{
            padding: "8px 12px",
            border: "1px solid black",
            backgroundColor: "#1890ff",
            color: "white",
            borderRadius: "4px",
            marginLeft: "10px",
            cursor: "pointer",
          }}
        >
          Adicionar Item
        </button>
      </form>

      <hr style={{ marginBottom: "1.5rem" }} />

      <table
        border="1"
        cellPadding="8"
        cellSpacing="0"
        style={{
          width: "100%",
          borderCollapse: "collapse",
          textAlign: "center",
        }}
      >
        <thead>
          <tr>
            <th>ID</th>
            <th>Nome</th>
            <th>Descrição</th>
            <th>Quantidade</th>
            <th>Ficheiro CAD</th>
            <th>Ficheiro CAM</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {items.length === 0 ? (
            <tr>
              <td colSpan="7">Sem itens disponíveis.</td>
            </tr>
          ) : (
            items.map((item) => (
              <tr key={item.id}>
                <td>{item.id}</td>
                <td>{item.name}</td>
                <td>{item.description}</td>
                <td>{item.quantity}</td>
                <td>
                  <a
                    href={`http://localhost:8000/files/${item.cad_file}`}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    {item.cad_file.split("_").slice(1).join("_")}
                  </a>
                </td>
                <td>
                  <a
                    href={`http://localhost:8000/files/${item.cam_file}`}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    {item.cam_file.split("_").slice(1).join("_")}
                  </a>
                </td>
                <td>
                  <button
                    onClick={() => handleDeleteItem(item.id)}
                    style={{
                      backgroundColor: "#ff4d4f",
                      color: "#fff",
                      border: "none",
                      padding: "5px 10px",
                      borderRadius: "4px",
                      cursor: "pointer",
                    }}
                  >
                    Remover
                  </button>
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}

export default Dashboard;
