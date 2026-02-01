import axios from 'axios';

const API_URL = '/api';

const api = axios.create({
    baseURL: API_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Add interceptor to include token
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

export const loginUser = async (username, password) => {
    const response = await api.post('/user/login', { username, password });
    if (response.data.access_token) {
        localStorage.setItem('token', response.data.access_token);
    }
    return response.data;
};

export const registerUser = async (username, password) => {
    return await api.post('/user/register', { username, password });
};

export const logMeal = async (mealData) => {
    return await api.post('/meal/log', mealData);
};

export const getScore = async () => {
    try {
        const response = await api.get('/digestion/score');
        return response.data;
    } catch (e) {
        return null; // Handle 404 gracefully
    }
};

export const getRecommendations = async () => {
    try {
        const response = await api.get('/recommendations');
        return response.data;
    } catch (e) {
        return {};
    }
};

export const getPatterns = async () => {
    try {
        const response = await api.get('/patterns/analysis');
        return response.data;
    } catch (e) {
        return { problem_foods: [], timing_stats: {}, risky_combinations: [] };
    }
};

export const getWeeklyHistory = async () => {
    try {
        const response = await api.get('/history/weekly');
        return response.data;
    } catch (e) {
        return [];
    }
};

export const getFullHistory = async () => {
    try {
        const response = await api.get('/history/full');
        return response.data;
    } catch (e) {
        return [];
    }
};

export default api;
