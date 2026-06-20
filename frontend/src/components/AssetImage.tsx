import React from 'react';
import { View, StyleSheet, Image, ImageStyle, ViewStyle } from 'react-native';
import { Ionicons } from '@expo/vector-icons';

interface AssetImageProps {
  base64?: string | null;
  size?: number;
  fallbackIcon?: keyof typeof Ionicons.glyphMap;
  fallbackColor?: string;
  style?: ImageStyle;
  containerStyle?: ViewStyle;
  borderRadius?: number;
}

export function AssetImage({
  base64,
  size = 60,
  fallbackIcon = 'leaf',
  fallbackColor = '#9D84B7',
  style,
  containerStyle,
  borderRadius = 8,
}: AssetImageProps) {
  if (base64) {
    return (
      <View style={[{ width: size, height: size }, containerStyle]}>
        <Image
          source={{ uri: `data:image/png;base64,${base64}` }}
          style={[
            { width: size, height: size, borderRadius },
            style,
          ]}
          resizeMode="cover"
        />
      </View>
    );
  }

  return (
    <View
      style={[
        styles.fallback,
        { width: size, height: size, borderRadius },
        containerStyle,
      ]}
    >
      <Ionicons name={fallbackIcon} size={size * 0.5} color={fallbackColor} />
    </View>
  );
}

const styles = StyleSheet.create({
  fallback: {
    backgroundColor: 'rgba(157, 132, 183, 0.15)',
    justifyContent: 'center',
    alignItems: 'center',
  },
});
