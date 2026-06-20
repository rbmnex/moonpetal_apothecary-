import React from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Alert,
} from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { Ionicons } from '@expo/vector-icons';
import { useAuthStore } from '../../src/stores/authStore';
import { useGameStore } from '../../src/stores/gameStore';
import { useRouter } from 'expo-router';
import { useFocusEffect } from '@react-navigation/native';

export default function ProfileScreen() {
  const { username, logout } = useAuthStore();
  const { user, discoveredRecipes, fetchGameState } = useGameStore();
  const router = useRouter();

  useFocusEffect(
    React.useCallback(() => {
      fetchGameState();
    }, [])
  );

  const handleLogout = () => {
    Alert.alert(
      'Logout',
      'Are you sure you want to leave the apothecary?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Logout',
          style: 'destructive',
          onPress: async () => {
            await logout();
            router.replace('/(auth)/login');
          },
        },
      ]
    );
  };

  return (
    <LinearGradient colors={['#1a1a2e', '#16213e', '#0f3460']} style={styles.container}>
      <ScrollView>
        {/* Header */}
        <View style={styles.header}>
          <Ionicons name="person-circle" size={80} color="#9D84B7" />
          <Text style={styles.username}>{username || 'Herbalist'}</Text>
          <Text style={styles.title}>Master Apothecary</Text>
        </View>

        {/* Stats */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Statistics</Text>
          <View style={styles.statsGrid}>
            <View style={styles.statCard}>
              <Ionicons name="cash" size={32} color="#FFD700" />
              <Text style={styles.statValue}>{user?.coins || 0}</Text>
              <Text style={styles.statLabel}>Coins</Text>
            </View>
            <View style={styles.statCard}>
              <Ionicons name="star" size={32} color="#9D84B7" />
              <Text style={styles.statValue}>{user?.reputation || 0}</Text>
              <Text style={styles.statLabel}>Reputation</Text>
            </View>
            <View style={styles.statCard}>
              <Ionicons name="flask" size={32} color="#7FE8A8" />
              <Text style={styles.statValue}>{discoveredRecipes.length}</Text>
              <Text style={styles.statLabel}>Recipes</Text>
            </View>
          </View>
        </View>

        {/* Current Conditions */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Current Conditions</Text>
          <View style={styles.conditionsCard}>
            <View style={styles.conditionRow}>
              <Ionicons 
                name={user?.current_weather === 'rain' ? 'rainy' : 'sunny'} 
                size={24} 
                color="#9D84B7" 
              />
              <Text style={styles.conditionText}>
                Weather: {user?.current_weather === 'rain' ? 'Rainy' : 'Clear'}
              </Text>
            </View>
            <View style={styles.conditionRow}>
              <Ionicons 
                name={user?.current_moon === 'full' ? 'moon' : 'moon-outline'} 
                size={24} 
                color="#E8DAEF" 
              />
              <Text style={styles.conditionText}>
                Moon: {user?.current_moon === 'full' ? 'Full Moon' : 'New Moon'}
              </Text>
            </View>
            <View style={styles.conditionRow}>
              <Ionicons 
                name={user?.time_of_day === 'night' ? 'moon' : 'sunny'} 
                size={24} 
                color="#FFD700" 
              />
              <Text style={styles.conditionText}>
                Time: {user?.time_of_day === 'night' ? 'Night' : 'Day'}
              </Text>
            </View>
          </View>
        </View>

        {/* Game Info */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>About</Text>
          <View style={styles.infoCard}>
            <Text style={styles.infoTitle}>Moonpetal Apothecary</Text>
            <Text style={styles.infoText}>
              A cozy fantasy game where you grow magical herbs, brew potions, and help villagers.
            </Text>
            <Text style={[styles.infoText, { marginTop: 12 }]}>
              Experiment with different herb combinations to discover new recipes!
            </Text>
          </View>
        </View>

        {/* Logout Button */}
        <View style={styles.section}>
          <TouchableOpacity style={styles.logoutButton} onPress={handleLogout}>
            <Ionicons name="log-out-outline" size={20} color="#fff" />
            <Text style={styles.logoutText}>Logout</Text>
          </TouchableOpacity>
        </View>
      </ScrollView>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  header: {
    alignItems: 'center',
    paddingTop: 60,
    paddingBottom: 20,
  },
  username: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#E8DAEF',
    marginTop: 12,
  },
  title: {
    fontSize: 14,
    color: '#9D84B7',
    marginTop: 4,
  },
  section: {
    padding: 20,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: '#E8DAEF',
    marginBottom: 16,
  },
  statsGrid: {
    flexDirection: 'row',
    gap: 12,
  },
  statCard: {
    flex: 1,
    backgroundColor: 'rgba(157, 132, 183, 0.1)',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: 'rgba(157, 132, 183, 0.3)',
  },
  statValue: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#E8DAEF',
    marginTop: 8,
  },
  statLabel: {
    fontSize: 12,
    color: '#9D84B7',
    marginTop: 4,
  },
  conditionsCard: {
    backgroundColor: 'rgba(157, 132, 183, 0.1)',
    borderRadius: 12,
    padding: 16,
    gap: 12,
    borderWidth: 1,
    borderColor: 'rgba(157, 132, 183, 0.3)',
  },
  conditionRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  conditionText: {
    color: '#E8DAEF',
    fontSize: 16,
  },
  infoCard: {
    backgroundColor: 'rgba(157, 132, 183, 0.1)',
    borderRadius: 12,
    padding: 16,
    borderWidth: 1,
    borderColor: 'rgba(157, 132, 183, 0.3)',
  },
  infoTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#E8DAEF',
    marginBottom: 8,
  },
  infoText: {
    color: '#D7BDE2',
    fontSize: 14,
    lineHeight: 20,
  },
  logoutButton: {
    flexDirection: 'row',
    backgroundColor: '#9D84B7',
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  logoutText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
});
