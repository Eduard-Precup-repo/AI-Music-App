import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import "C:/AIMusicApp/Frontend/ai-music-ui/src/Pages/signUpPage/signUp.css"
import Button from '../../Components/Buttons/button';
import NavBar from '../../Components/navigationBar/navBar';
import api from '../../api/axios';
import { useAuth } from '../../context/AuthContext';

function Login({ onSuccess }) {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const navigate = useNavigate();
    const { login } = useAuth();

    const handleLogin = async (e) => {
        e.preventDefault();
        try {
            const response = await api.post('/auth/authenticate', { email, password });

            // If account is disabled but user is valid
            if (response.data.message) {
                alert(response.data.message);
                return;
            }

            if (response.data.token) {
                // Store token for future authenticated requests
                login(response.data.token);
                if (onSuccess) onSuccess();
                navigate('/');
            }
        } catch (error) {
            const errorMessage = error.response?.data?.message || "Invalid credentials";
            alert(errorMessage);
        }
    };

    return (
        <div className="signup-page">
            <div><NavBar></NavBar></div>
            <div className="signup-content">
                <div className="signup-card">
                    <h2 className='title'>Sign In</h2>
                    <form className='card-content' onSubmit={handleLogin}>
                        <input
                            className='input-field'
                            type="email"
                            placeholder="Email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            required
                        />
                        <input
                            className='input-field'
                            type="password"
                            placeholder="Password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                        />
                        <Button
                            className='button'
                            text={"SIGN IN"}
                            type="submit"
                        />
                    </form>
                </div>
            </div>
        </div>
    );
}

export default Login;