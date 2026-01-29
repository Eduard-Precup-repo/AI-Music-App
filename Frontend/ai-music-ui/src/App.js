import { Routes, Route } from "react-router-dom";
import './App.css';
import Home from './Pages/homePage/home.jsx';
import SignUp from './Pages/signUpPage/signUp.jsx';
import Login from "./Pages/logInPage/logIn.jsx";
import { AuthProvider } from "./context/AuthContext.js";

function App() {

  return (
    <AuthProvider>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/home" element={<Home />} />
        <Route path="/sign-up" element={<SignUp />} />
        <Route path="/sign-in" element={<Login />} />
      </Routes>
    </AuthProvider>
  );

}
export default App;