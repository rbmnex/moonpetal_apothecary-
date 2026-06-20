import React, { useEffect } from 'react';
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
import { useGameStore } from '../../src/stores/gameStore';
import { useFocusEffect } from '@react-navigation/native';
import { AssetImage } from '../../src/components/AssetImage';

export default function VillagersScreen() {
  const { activeRequests, potions, villagerImages, fetchGameState, fulfillRequest } = useGameStore();

  useFocusEffect(
    React.useCallback(() => {
      fetchGameState();
    }, [])
  );

  const handleFulfill = async (villagerId: string, potionType: string) => {
    try {
      const result = await fulfillRequest(villagerId, potionType);
      Alert.alert(
        'Request Fulfilled!',
        `You earned ${result.coins_earned} coins and ${result.reputation_earned} reputation!`
      );
    } catch (error: any) {
      Alert.alert('Error', error.message);
    }
  };

  const getPotionName = (potionType: string) => {
    // Convert snake_case to Title Case
    return potionType
      .split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ');
  };

  const hasPotion = (potionType: string) => {
    const potion = potions.find(p => p.potion_type === potionType);
    return potion && potion.quantity > 0;
  };

  return (
    <LinearGradient colors={['#1a1a2e', '#16213e', '#0f3460']} style={styles.container}>
      <ScrollView>
        {/* Header */}
        <View style={styles.header}>
          <Text style={styles.headerTitle}>Villager Requests</Text>
          <Text style={styles.headerSubtitle}>Help the townspeople with your potions</Text>
        </View>

        {/* Active Requests */}
        <View style={styles.section}>
          {activeRequests.length > 0 ? (
            activeRequests.map((request) => (
              <View key={request.villager_id} style={styles.requestCard}>
                <View style={styles.requestHeader}>
                  <View style={styles.villagerInfo}>
                    <AssetImage
                      base64={villagerImages[request.villager_id]}
                      size={72}
                      fallbackIcon="person-circle"
                      fallbackColor="#9D84B7"
                      borderRadius={36}
                    />
                    <View style={styles.villagerText}>
                      <Text style={styles.villagerName}>{request.villager_name}</Text>
                      <Text style={styles.ailment}>{request.ailment}</Text>
                    </View>
                  </View>
                </View>

                <Text style={styles.dialogue}>"{request.dialogue}"</Text>

                <View style={styles.requestDetails}>
                  <View style={styles.requestedPotion}>
                    <Ionicons name="flask" size={20} color="#9D84B7" />
                    <Text style={styles.potionNeeded}>
                      Needs: {getPotionName(request.requested_potion)}
                    </Text>
                  </View>
                  
                  <View style={styles.rewards}>
                    <View style={styles.reward}>
                      <Ionicons name="cash" size={16} color="#FFD700" />
                      <Text style={styles.rewardText}>{request.reward_coins}</Text>
                    </View>
                    <View style={styles.reward}>
                      <Ionicons name="star" size={16} color="#9D84B7" />
                      <Text style={styles.rewardText}>{request.reward_reputation}</Text>
                    </View>
                  </View>
                </View>

                <TouchableOpacity
                  style={[
                    styles.fulfillButton,
                    !hasPotion(request.requested_potion) && styles.fulfillButtonDisabled,
                  ]}
                  onPress={() => handleFulfill(request.villager_id, request.requested_potion)}
                  disabled={!hasPotion(request.requested_potion)}
                >
                  <Text style={styles.fulfillButtonText}>
                    {hasPotion(request.requested_potion) ? 'Fulfill Request' : 'Potion Not Available'}
                  </Text>
                </TouchableOpacity>
              </View>
            ))
          ) : (
            <View style={styles.emptyContainer}>
              <Ionicons name="checkmark-circle" size={64} color="#7FE8A8" />
              <Text style={styles.emptyText}>No active requests</Text>
              <Text style={styles.emptySubtext}>Check back soon for new villagers in need!</Text>
            </View>
          )}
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
    padding: 20,
    paddingTop: 60,
  },
  headerTitle: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#E8DAEF',
  },
  headerSubtitle: {
    fontSize: 14,
    color: '#D7BDE2',
    marginTop: 4,
  },
  section: {
    padding: 20,
  },
  requestCard: {
    backgroundColor: 'rgba(157, 132, 183, 0.1)',
    borderRadius: 16,
    padding: 20,
    marginBottom: 16,
    borderWidth: 1,
    borderColor: 'rgba(157, 132, 183, 0.3)',
  },
  requestHeader: {
    marginBottom: 12,
  },
  villagerInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  villagerText: {
    flex: 1,
  },
  villagerName: {
    fontSize: 20,
    fontWeight: '600',
    color: '#E8DAEF',
  },
  ailment: {
    fontSize: 14,
    color: '#9D84B7',
    textTransform: 'capitalize',
  },
  dialogue: {
    fontSize: 14,
    color: '#D7BDE2',
    fontStyle: 'italic',
    marginBottom: 16,
    lineHeight: 20,
  },
  requestDetails: {
    gap: 12,
    marginBottom: 16,
  },
  requestedPotion: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  potionNeeded: {
    color: '#E8DAEF',
    fontSize: 14,
  },
  rewards: {
    flexDirection: 'row',
    gap: 16,
  },
  reward: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  rewardText: {
    color: '#E8DAEF',
    fontSize: 14,
    fontWeight: '600',
  },
  fulfillButton: {
    backgroundColor: '#9D84B7',
    padding: 14,
    borderRadius: 12,
    alignItems: 'center',
  },
  fulfillButtonDisabled: {
    opacity: 0.5,
  },
  fulfillButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  emptyContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 60,
  },
  emptyText: {
    color: '#E8DAEF',
    fontSize: 20,
    fontWeight: '600',
    marginTop: 16,
  },
  emptySubtext: {
    color: '#9D84B7',
    fontSize: 14,
    marginTop: 8,
  },
});
