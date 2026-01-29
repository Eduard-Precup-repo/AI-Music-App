import axios from 'axios';

const api = axios.create({
    // Change this to the root API version path
    baseURL: 'http://localhost:8080/api/v1'
});

api.interceptors.request.use((config) => {
    const token = localStorage.getItem('token');
    if (token) {
        // This correctly attaches the JWT from your AuthContext/LocalStorage
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
}, (error) => {
    return Promise.reject(error);
});

export default api;