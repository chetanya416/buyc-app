import { useEffect, useState } from "react";

function App() {
  // ✅ LOGIN STATE
  const [loggedIn, setLoggedIn] = useState(false);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  // EXISTING STATES
  const [cars, setCars] = useState([]);
  const [title, setTitle] = useState("");
  const [price, setPrice] = useState("");
  const [kms, setKms] = useState("");
  const [editId, setEditId] = useState(null);

  const [imageUrl, setImageUrl] = useState("");
  const [description, setDescription] = useState("");

  const [minPrice, setMinPrice] = useState("");
  const [maxPrice, setMaxPrice] = useState("");
  const [maxKms, setMaxKms] = useState("");
  const [color, setColor] = useState("");

  // ✅ LOGIN FUNCTION
  const loginUser = () => {
    fetch("http://127.0.0.1:5000/login", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ username, password })
    })
    .then(res => res.json())
    .then(data => {
      if (data.user_id) {
        localStorage.setItem("user", data.user_id); // ✅ STORE LOGIN
        setLoggedIn(true);
      } else {
        alert("Login failed");
      }
    });
  };

  // ✅ CHECK LOGIN ON REFRESH
  useEffect(() => {
    if (localStorage.getItem("user")) {
      setLoggedIn(true);
    }
  }, []);

  const fetchCars = () => {
    fetch("http://127.0.0.1:5000/inventory")
      .then(res => res.json())
      .then(data => setCars(data));
  };

  useEffect(() => {
    if (loggedIn) fetchCars();
  }, [loggedIn]);

  const handleSubmit = () => {
    if (editId) {
      fetch(`http://127.0.0.1:5000/inventory/update/${editId}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title,
          price: Number(price),
          kms: Number(kms),
          image_url: imageUrl,
          description
        })
      }).then(() => {
        resetForm();
        setEditId(null);
        fetchCars();
      });
    } else {
      fetch("http://127.0.0.1:5000/inventory/add", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          oem_specs_id: 1,
          title,
          price: Number(price),
          kms: Number(kms),
          image_url: imageUrl,
          description
        })
      }).then(() => {
        resetForm();
        fetchCars();
      });
    }
  };

  const deleteCar = (id) => {
    fetch("http://127.0.0.1:5000/inventory/delete", {
      method: "DELETE",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ids: [id] })
    }).then(fetchCars);
  };

  const editCar = (car) => {
    setEditId(car.id);
    setTitle(car.title);
    setPrice(car.price);
    setKms(car.kms);
    setImageUrl(car.image_url || "");
    setDescription(car.description || "");
  };

  const resetForm = () => {
    setTitle("");
    setPrice("");
    setKms("");
    setImageUrl("");
    setDescription("");
  };

  const applyFilters = () => {
    const params = new URLSearchParams();

    if (minPrice) params.append("min_price", minPrice);
    if (maxPrice) params.append("max_price", maxPrice);
    if (maxKms) params.append("max_kms", maxKms);
    if (color) params.append("color", color);

    const url = `http://127.0.0.1:5000/inventory?${params.toString()}`;

    fetch(url)
      .then(res => res.json())
      .then(data => setCars(data));
  };

  const clearFilters = () => {
    setMinPrice("");
    setMaxPrice("");
    setMaxKms("");
    setColor("");
    fetchCars();
  };

  // ✅ LOGOUT FUNCTION
  const logout = () => {
    localStorage.removeItem("user");
    setLoggedIn(false);
  };

  const inputStyle = {
    display: "block",
    width: "100%",
    margin: "10px 0",
    padding: "10px",
    borderRadius: "5px",
    border: "1px solid #ccc"
  };

  const buttonStyle = {
    width: "100%",
    padding: "10px",
    background: "#007bff",
    color: "white",
    border: "none",
    borderRadius: "5px",
    cursor: "pointer"
  };

  const smallBtn = {
    marginRight: 10,
    padding: "5px 10px",
    border: "none",
    borderRadius: "5px",
    cursor: "pointer",
    background: "#eee"
  };

  // ✅ LOGIN UI
  if (!loggedIn) {
    return (
      <div style={{ textAlign: "center", marginTop: 100 }}>
        <h2>Login</h2>

        <input placeholder="Username"
          onChange={(e) => setUsername(e.target.value)} /><br/>

        <input placeholder="Password" type="password"
          onChange={(e) => setPassword(e.target.value)} /><br/>

        <button onClick={loginUser}>Login</button>
      </div>
    );
  }

  return (
    <div style={{
      fontFamily: "Arial",
      background: "#f5f7fa",
      minHeight: "100vh",
      padding: "20px"
    }}>
      {/* ✅ LOGOUT BUTTON */}
      <button onClick={logout} style={{ float: "right" }}>
        Logout
      </button>

      <h1 style={{ textAlign: "center" }}>🚗 Car Marketplace</h1>

      {/* FORM */}
      <div style={{
        background: "white",
        padding: 20,
        borderRadius: 10,
        maxWidth: 500,
        margin: "auto",
        boxShadow: "0 2px 10px rgba(0,0,0,0.1)"
      }}>
        <h2>{editId ? "Edit Car" : "Add Car"}</h2>

        <input placeholder="Title" value={title}
          onChange={(e) => setTitle(e.target.value)}
          style={inputStyle}
        />

        <input placeholder="Price" value={price}
          onChange={(e) => setPrice(e.target.value)}
          style={inputStyle}
        />

        <input placeholder="KMS" value={kms}
          onChange={(e) => setKms(e.target.value)}
          style={inputStyle}
        />

        <input placeholder="Image URL" value={imageUrl}
          onChange={(e) => setImageUrl(e.target.value)}
          style={inputStyle}
        />

        <input placeholder="Description" value={description}
          onChange={(e) => setDescription(e.target.value)}
          style={inputStyle}
        />

        <button onClick={handleSubmit} style={buttonStyle}>
          {editId ? "Update" : "Add"}
        </button>
      </div>

      {/* rest of your UI unchanged */}
    </div>
  );
}

export default App;