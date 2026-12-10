import api from './api';

export interface STARStory {
  id: number;
  title: string;
  situation: string;
  task: string;
  action: string;
  result: string;
  tags: string[];
}

export interface InterviewQuestion {
  text: string;
  category: string;
  intent: string;
}

export interface AnswerEvaluation {
  score: number;
  top_down_score?: number;
  estimated_spoken_seconds?: number;
  feedback: string;
  improved_answer: string;
  tips: string[];
}

export const interviewService = {
  getStories: async () => {
    const response = await api.get<{ stories: STARStory[] }>('/interview/stories');
    return response.data.stories;
  },
  saveStory: async (story: Omit<STARStory, 'id'>) => {
    const response = await api.post('/interview/stories', story);
    return response.data;
  },
  generateSTAR: async (description: string) => {
    const response = await api.post<Omit<STARStory, 'id' | 'tags'>>('/interview/generate-star', { description });
    return response.data;
  },
  deleteStory: async (id: number) => {
    const response = await api.delete(`/interview/stories/${id}`);
    return response.data;
  },
  generateQuestions: async (payload: { job_id?: number; job_title?: string; job_description?: string; count?: number; round_type?: string }) => {
    const response = await api.post<{ questions: InterviewQuestion[] }>('/interview/questions', payload);
    return response.data.questions;
  },
  evaluateAnswer: async (payload: { question: string; answer: string; job_title?: string; round_type?: string }) => {
    const response = await api.post<AnswerEvaluation>('/interview/evaluate-answer', payload);
    return response.data;
  }
};
