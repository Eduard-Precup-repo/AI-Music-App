import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import './signUp.css';
import Button from '../../Components/Buttons/button';
import NavBar from '../../Components/navigationBar/navBar';
import api from '../../api/axios';

function SignUp() {

    const [email, setEmail] = useState('');
    const [firstName, setFirstName] = useState('');
    const [lastName, setLastName] = useState('');
    const [password, setPassword] = useState('');
    const navigate = useNavigate();

    const handleRegister = async (e) => {
        e.preventDefault();
        try {
            const response = await api.post('/auth/register', {
                firstName,
                lastName,
                email,
                password
            });

            alert(response.data.message);
            navigate('/sign-in');
        } catch (error) {
            const errorMessage = error.response?.data?.message || "An unexpected error occurred";
            alert(errorMessage);
        }
    };

    return (
        <div className="signup-page">
            <div><NavBar></NavBar></div>
            <div className="signup-content">
                <div className="signup-card">
                    <h2 className='title'>Create an Account</h2>
                    <form className='card-content' onSubmit={handleRegister}>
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
                            type='firstName'
                            placeholder='First Name'
                            value={firstName}
                            onChange={(e) => setFirstName(e.target.value)}
                            required
                        />
                        <input
                            className='input-field'
                            type='lastName'
                            placeholder='Last Name'
                            value={lastName}
                            onChange={(e) => setLastName(e.target.value)}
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
                        <Button className='button' text={"SIGN UP"} type="submit"></Button>
                    </form>
                </div>
            </div>
        </div>
    );
}

export default SignUp;