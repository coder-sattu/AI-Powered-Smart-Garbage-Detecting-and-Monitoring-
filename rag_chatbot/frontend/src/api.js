import axios from 'axios';

const API_URL = 'http://127.0.0.1:8000/api';

export const askQuestion = async (query) => {
  try {
    const response = await axios.post(`${API_URL}/chat/`, { query });
    return response.data.answer;
  } catch (error) {
    if (error.response && error.response.data && error.response.data.error) {
       throw new Error(error.response.data.error);
    }
    throw new Error('An error occurred while communicating with the server.');
  }
};
