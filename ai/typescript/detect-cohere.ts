// ruleid: detect-cohere
import { CohereClientV2 } from 'cohere-ai';

const token = process.env.COHERE_API_KEY;

// ruleid: detect-cohere
const cohere = new CohereClientV2({ token });

// ruleid: detect-cohere
const response = await cohere.chat({
  messages: [{ role: 'user', content: 'What is the best French cheese?' }],
  model: 'command-r-plus',
});

console.log('Chat:', response);
