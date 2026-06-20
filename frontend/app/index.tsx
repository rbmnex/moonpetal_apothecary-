import { Redirect } from 'expo-router';
import { useAuthStore } from '@/src/stores/authStore';

export default function Index() {
  const { token } = useAuthStore();
  
  if (token) {
    return <Redirect href="/(tabs)/garden" />;
  }
  
  return <Redirect href="/(auth)/login" />;
}
