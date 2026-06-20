import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  RefreshControl,
  Alert,
  Modal,
  FlatList,
} from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { Ionicons } from '@expo/vector-icons';
import { useGameStore } from '../../src/stores/gameStore';
import { useFocusEffect } from '@react-navigation/native';
import { AssetImage } from '../../src/components/AssetImage';

export default function GardenScreen() {
  const { user, garden, inventory, allHerbs, herbImages, fetchGameState, plantHerb, harvestHerb } = useGameStore();
  const [refreshing, setRefreshing] = useState(false);
  const [selectedPlot, setSelectedPlot] = useState<number | null>(null);
  const [showPlantModal, setShowPlantModal] = useState(false);

  useFocusEffect(
    React.useCallback(() => {
      fetchGameState();
    }, [])
  );

  const onRefresh = async () => {
    setRefreshing(true);
    await fetchGameState();
    setRefreshing(false);
  };

  const handlePlotPress = (plot: any) => {
    if (plot.herb_type && plot.is_ready) {
      // Ready to harvest
      handleHarvest(plot.plot_id);
    } else if (!plot.herb_type) {
      // Empty plot, show plant menu
      setSelectedPlot(plot.plot_id);
      setShowPlantModal(true);
    } else {
      // Growing, show time remaining
      const now = new Date();
      const readyAt = new Date(plot.ready_at);
      const remaining = Math.max(0, Math.floor((readyAt.getTime() - now.getTime()) / 1000 / 60));
      Alert.alert('Growing', `This herb will be ready in ${remaining} minutes`);
    }
  };

  const handlePlant = async (herbType: string) => {
    if (selectedPlot === null) return;
    
    try {
      await plantHerb(selectedPlot, herbType);
      setShowPlantModal(false);
      Alert.alert('Success', 'Herb planted successfully!');
    } catch (error: any) {
      Alert.alert('Error', error.message);
    }
  };

  const handleHarvest = async (plotId: number) => {
    try {
      await harvestHerb(plotId);
      Alert.alert('Success', 'Herb harvested!');
    } catch (error: any) {
      Alert.alert('Error', error.message);
    }
  };

  const getHerbInfo = (herbType: string) => {
    return allHerbs.find(h => h.type === herbType);
  };

  const getInventoryCount = (herbType: string) => {
    const item = inventory.find(i => i.herb_type === herbType);
    return item ? item.quantity : 0;
  };

  if (!user || !garden) {
    return (
      <LinearGradient colors={['#1a1a2e', '#16213e']} style={styles.container}>
        <View style={styles.loadingContainer}>
          <Text style={styles.loadingText}>Loading your garden...</Text>
        </View>
      </LinearGradient>
    );
  }

  // Render weather indicator
  const weatherIcon = user.current_weather === 'rain' ? 'rainy' : 'sunny';
  const moonIcon = user.current_moon === 'full' ? 'moon' : 'moon-outline';

  return (
    <LinearGradient colors={['#1a1a2e', '#16213e', '#0f3460']} style={styles.container}>
      <ScrollView
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
      >
        {/* Header */}
        <View style={styles.header}>
          <View>
            <Text style={styles.headerTitle}>Your Garden</Text>
            <Text style={styles.headerSubtitle}>Grow magical herbs under moonlight</Text>
          </View>
          <View style={styles.weatherContainer}>
            <Ionicons name={weatherIcon} size={24} color="#9D84B7" />
            <Ionicons name={moonIcon} size={24} color="#E8DAEF" style={{ marginLeft: 8 }} />
          </View>
        </View>

        {/* Stats */}
        <View style={styles.statsContainer}>
          <View style={styles.statBox}>
            <Ionicons name="cash" size={20} color="#FFD700" />
            <Text style={styles.statText}>{user.coins}</Text>
          </View>
          <View style={styles.statBox}>
            <Ionicons name="star" size={20} color="#9D84B7" />
            <Text style={styles.statText}>{user.reputation}</Text>
          </View>
        </View>

        {/* Garden Plots */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Garden Plots</Text>
          <View style={styles.plotsGrid}>
            {garden.plots.map((plot) => {
              const herbInfo = plot.herb_type ? getHerbInfo(plot.herb_type) : null;
              
              return (
                <TouchableOpacity
                  key={plot.plot_id}
                  style={[
                    styles.plot,
                    plot.herb_type && !plot.is_ready && styles.plotGrowing,
                    plot.is_ready && styles.plotReady,
                  ]}
                  onPress={() => handlePlotPress(plot)}
                >
                  {plot.herb_type ? (
                    <View style={styles.plotContent}>
                      <AssetImage
                        base64={herbImages[plot.herb_type]}
                        size={64}
                        fallbackIcon="leaf"
                        fallbackColor={plot.is_ready ? '#7FE8A8' : '#9D84B7'}
                        borderRadius={32}
                      />
                      <Text style={styles.plotHerbName} numberOfLines={1}>
                        {herbInfo?.name || plot.herb_type}
                      </Text>
                      {plot.is_ready && (
                        <Text style={styles.plotReadyText}>Ready!</Text>
                      )}
                    </View>
                  ) : (
                    <View style={styles.plotContent}>
                      <Ionicons name="add-circle-outline" size={32} color="#6C6C6C" />
                      <Text style={styles.plotEmptyText}>Empty</Text>
                    </View>
                  )}
                </TouchableOpacity>
              );
            })}
          </View>
        </View>

        {/* Inventory */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Herb Inventory</Text>
          <View style={styles.inventoryContainer}>
            {inventory.length > 0 ? (
              inventory.map((item) => {
                const herbInfo = getHerbInfo(item.herb_type);
                return (
                  <View key={item.herb_type} style={styles.inventoryItem}>
                    <AssetImage
                      base64={herbImages[item.herb_type]}
                      size={40}
                      fallbackIcon="leaf"
                      fallbackColor="#7FE8A8"
                      borderRadius={20}
                    />
                    <Text style={styles.inventoryText}>
                      {herbInfo?.name || item.herb_type}
                    </Text>
                    <Text style={styles.inventoryCount}>×{item.quantity}</Text>
                  </View>
                );
              })
            ) : (
              <Text style={styles.emptyText}>No herbs in inventory. Harvest from your garden!</Text>
            )}
          </View>
        </View>
      </ScrollView>

      {/* Plant Selection Modal */}
      <Modal
        visible={showPlantModal}
        transparent
        animationType="slide"
        onRequestClose={() => setShowPlantModal(false)}
      >
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Plant an Herb</Text>
              <TouchableOpacity onPress={() => setShowPlantModal(false)}>
                <Ionicons name="close" size={24} color="#E8DAEF" />
              </TouchableOpacity>
            </View>
            
            <FlatList
              data={allHerbs.filter(h => getInventoryCount(h.type) > 0)}
              keyExtractor={(item) => item.id}
              renderItem={({ item }) => (
                <TouchableOpacity
                  style={styles.herbOption}
                  onPress={() => handlePlant(item.type)}
                >
                  <View style={styles.herbOptionLeft}>
                    <AssetImage
                      base64={herbImages[item.type]}
                      size={50}
                      fallbackIcon="leaf"
                      fallbackColor="#7FE8A8"
                      borderRadius={25}
                    />
                    <View style={styles.herbOptionInfo}>
                      <Text style={styles.herbOptionName}>{item.name}</Text>
                      <Text style={styles.herbOptionRarity}>{item.rarity}</Text>
                      <Text style={styles.herbOptionTime}>
                        {item.growth_time_minutes} min to grow
                      </Text>
                    </View>
                  </View>
                  <Text style={styles.herbOptionCount}>×{getInventoryCount(item.type)}</Text>
                </TouchableOpacity>
              )}
              ListEmptyComponent={
                <Text style={styles.emptyModalText}>
                  No herbs available. Harvest more or wait for herbs to grow!
                </Text>
              }
            />
          </View>
        </View>
      </Modal>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    color: '#E8DAEF',
    fontSize: 16,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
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
  weatherContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  statsContainer: {
    flexDirection: 'row',
    paddingHorizontal: 20,
    gap: 12,
  },
  statBox: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(157, 132, 183, 0.2)',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 12,
    gap: 8,
  },
  statText: {
    color: '#E8DAEF',
    fontSize: 16,
    fontWeight: '600',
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
  plotsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
  },
  plot: {
    width: '31%',
    aspectRatio: 1,
    backgroundColor: 'rgba(255, 255, 255, 0.05)',
    borderRadius: 12,
    padding: 12,
    borderWidth: 1,
    borderColor: 'rgba(157, 132, 183, 0.3)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  plotGrowing: {
    borderColor: 'rgba(157, 132, 183, 0.6)',
    backgroundColor: 'rgba(157, 132, 183, 0.1)',
  },
  plotReady: {
    borderColor: '#7FE8A8',
    backgroundColor: 'rgba(127, 232, 168, 0.1)',
  },
  plotContent: {
    alignItems: 'center',
    gap: 4,
  },
  plotHerbName: {
    color: '#E8DAEF',
    fontSize: 12,
    textAlign: 'center',
  },
  plotReadyText: {
    color: '#7FE8A8',
    fontSize: 10,
    fontWeight: '600',
  },
  plotEmptyText: {
    color: '#6C6C6C',
    fontSize: 12,
  },
  inventoryContainer: {
    gap: 8,
  },
  inventoryItem: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(157, 132, 183, 0.1)',
    padding: 12,
    borderRadius: 8,
    gap: 12,
  },
  inventoryText: {
    flex: 1,
    color: '#E8DAEF',
    fontSize: 14,
  },
  inventoryCount: {
    color: '#9D84B7',
    fontSize: 14,
    fontWeight: '600',
  },
  emptyText: {
    color: '#9D84B7',
    fontSize: 14,
    textAlign: 'center',
    fontStyle: 'italic',
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.7)',
    justifyContent: 'flex-end',
  },
  modalContent: {
    backgroundColor: '#1a1a2e',
    borderTopLeftRadius: 24,
    borderTopRightRadius: 24,
    paddingTop: 24,
    paddingHorizontal: 20,
    paddingBottom: 40,
    maxHeight: '70%',
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 20,
  },
  modalTitle: {
    fontSize: 22,
    fontWeight: 'bold',
    color: '#E8DAEF',
  },
  herbOption: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: 'rgba(157, 132, 183, 0.1)',
    padding: 16,
    borderRadius: 12,
    marginBottom: 12,
  },
  herbOptionLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
    gap: 12,
  },
  herbOptionInfo: {
    flex: 1,
  },
  herbOptionName: {
    color: '#E8DAEF',
    fontSize: 16,
    fontWeight: '600',
  },
  herbOptionRarity: {
    color: '#9D84B7',
    fontSize: 12,
    textTransform: 'capitalize',
  },
  herbOptionTime: {
    color: '#D7BDE2',
    fontSize: 11,
  },
  herbOptionCount: {
    color: '#7FE8A8',
    fontSize: 16,
    fontWeight: '600',
  },
  emptyModalText: {
    color: '#9D84B7',
    fontSize: 14,
    textAlign: 'center',
    padding: 20,
  },
});
