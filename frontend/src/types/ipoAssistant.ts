export interface IpoChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface IpoChatRequest {
  message: string;
  history?: IpoChatMessage[];
}

export interface IpoChatResponse {
  reply: string;
}