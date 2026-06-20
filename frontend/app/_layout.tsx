import { Stack, useRouter, useSegments } from "expo-router";
import * as SplashScreen from "expo-splash-screen";
import { useEffect, useState } from "react";
import { LogBox, View } from "react-native";

import { useIconFonts } from "@/src/hooks/use-icon-fonts";
import { useAuthStore } from "@/src/stores/authStore";
import { useGameStore } from "@/src/stores/gameStore";

// Disable logbox errors
LogBox.ignoreAllLogs(true)

SplashScreen.preventAutoHideAsync();

function InitialLayout() {
  const { token, loadToken } = useAuthStore();
  const { fetchAllAssets } = useGameStore();
  const segments = useSegments();
  const router = useRouter();
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    (async () => {
      await loadToken();
      setIsReady(true);
    })();
  }, []);

  useEffect(() => {
    if (!isReady) return;

    const inAuthGroup = segments[0] === '(auth)';

    if (!token && !inAuthGroup) {
      router.replace('/(auth)/login');
    } else if (token && inAuthGroup) {
      router.replace('/(tabs)/garden');
    }

    // Pre-fetch all asset images when logged in
    if (token) {
      fetchAllAssets();
    }
  }, [token, segments, isReady]);

  return <Stack screenOptions={{ headerShown: false }} />;
}

export default function RootLayout() {
  const [loaded, error] = useIconFonts();

  useEffect(() => {
    if (loaded || error) {
      SplashScreen.hideAsync();
    }
  }, [loaded, error]);

  if (!loaded && !error) return null;

  return <InitialLayout />;
}
