import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Alert,
  FlatList,
} from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { Ionicons } from '@expo/vector-icons';
import { useGameStore } from '../../src/stores/gameStore';
import { useFocusEffect } from '@react-navigation/native';
import { AssetImage } from '../../src/components/AssetImage';

export default function BrewingScreen() {
  const { inventory, potions, discoveredRecipes, allHerbs, herbImages, potionImages, fetchGameState, brewPotion } = useGameStore();
  const [selectedIngredients, setSelectedIngredients] = useState<string[]>([]);
  const [brewing, setBrewing] = useState(false);

  useFocusEffect(
    React.useCallback(() => {
      fetchGameState();
    }, [])
  );

  const getHerbInfo = (herbType: string) => {
    return allHerbs.find(h => h.type === herbType);
  };

  const getInventoryCount = (herbType: string) => {
    const item = inventory.find(i => i.herb_type === herbType);
    return item ? item.quantity : 0;
  };

  const toggleIngredient = (herbType: string) => {
    if (selectedIngredients.includes(herbType)) {
      setSelectedIngredients(selectedIngredients.filter(h => h !== herbType));
    } else if (selectedIngredients.length < 2) {
      setSelectedIngredients([...selectedIngredients, herbType]);
    } else {
      Alert.alert('Maximum Reached', 'You can only select 2 ingredients');
    }
  };

  const handleBrew = async () => {
    if (selectedIngredients.length !== 2) {
      Alert.alert('Invalid Selection', 'Please select exactly 2 ingredients');
      return;
    }

    setBrewing(true);
    try {
      const result = await brewPotion(selectedIngredients);
      if (result.success) {
        Alert.alert(
          result.newly_discovered ? 'New Recipe Discovered!' : 'Potion Brewed!',
          `You created ${result.name}!`
        );
      } else {
        Alert.alert('Brewing Failed', result.message || 'These ingredients don\'t make a potion');
      }
      setSelectedIngredients([]);
    } catch (error: any) {
      Alert.alert('Error', error.message);
    } finally {
      setBrewing(false);
    }
  };

  return (
    <LinearGradient colors={['#1a1a2e', '#16213e', '#0f3460']} style={styles.container}>
      <ScrollView>
        {/* Header */}
        <View style={styles.header}>
          <Text style={styles.headerTitle}>Brewing Cauldron</Text>
          <Text style={styles.headerSubtitle}>Mix herbs to discover potions</Text>
        </View>

        {/* Cauldron/Brewing Area */}
        <View style={styles.cauldronSection}>
          <View style={styles.cauldron}>
            <Ionicons name="flask" size={64} color="#9D84B7" />
            <View style={styles.ingredientsDisplay}>
              {selectedIngredients.length > 0 ? (
                selectedIngredients.map((herb, index) => {
                  const herbInfo = getHerbInfo(herb);
                  return (
                    <View key={index} style={styles.selectedIngredient}>
                      <Ionicons name="leaf" size={20} color="#7FE8A8" />
                      <Text style={styles.selectedIngredientText}>
                        {herbInfo?.name || herb}
                      </Text>
                    </View>
                  );
                })
              ) : (
                <Text style={styles.emptyText}>Select 2 ingredients</Text>
              )}
            </View>
            <TouchableOpacity
              style={[
                styles.brewButton,
                (selectedIngredients.length !== 2 || brewing) && styles.brewButtonDisabled,
              ]}
              onPress={handleBrew}
              disabled={selectedIngredients.length !== 2 || brewing}
            >
              <Text style={styles.brewButtonText}>
                {brewing ? 'Brewing...' : 'Brew Potion'}
              </Text>
            </TouchableOpacity>
          </View>
        </View>

        {/* Available Herbs */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Available Herbs</Text>
          <View style={styles.herbsGrid}>
            {inventory.map((item) => {
              const herbInfo = getHerbInfo(item.herb_type);
              const isSelected = selectedIngredients.includes(item.herb_type);
              
              return (
                <TouchableOpacity
                  key={item.herb_type}
                  style={[
                    styles.herbCard,
                    isSelected && styles.herbCardSelected,
                  ]}
                  onPress={() => toggleIngredient(item.herb_type)}
                >
                  <AssetImage
                    base64={herbImages[item.herb_type]}
                    size={56}
                    fallbackIcon="leaf"
                    fallbackColor={isSelected ? '#7FE8A8' : '#9D84B7'}
                    borderRadius={28}
                  />
                  <Text style={styles.herbName}>{herbInfo?.name || item.herb_type}</Text>
                  <Text style={styles.herbCount}>×{item.quantity}</Text>
                </TouchableOpacity>
              );
            })}
          </View>
          {inventory.length === 0 && (
            <Text style={styles.emptyText}>No herbs available. Grow and harvest herbs first!</Text>
          )}
        </View>

        {/* Discovered Recipes */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Discovered Recipes</Text>
          {discoveredRecipes.map((recipe) => (
            <View key={recipe.potion_type} style={styles.recipeCard}>
              <View style={styles.recipeHeader}>
                <AssetImage
                  base64={potionImages[recipe.potion_type]}
                  size={44}
                  fallbackIcon="flask"
                  fallbackColor="#9D84B7"
                  borderRadius={22}
                />
                <Text style={styles.recipeName}>{recipe.name}</Text>
              </View>
              <Text style={styles.recipeDescription}>{recipe.description}</Text>
              <View style={styles.recipeIngredients}>
                {recipe.ingredients.map((ing, idx) => {
                  const herbInfo = getHerbInfo(ing);
                  return (
                    <Text key={idx} style={styles.recipeIngredient}>
                      • {herbInfo?.name || ing}
                    </Text>
                  );
                })}
              </View>
            </View>
          ))}
          {discoveredRecipes.length === 0 && (
            <Text style={styles.emptyText}>No recipes discovered yet. Experiment with ingredients!</Text>
          )}
        </View>

        {/* Potion Inventory */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Potion Inventory</Text>
          {potions.map((potion) => (
            <View key={potion.potion_type} style={styles.potionCard}>
              <AssetImage
                base64={potionImages[potion.potion_type]}
                size={50}
                fallbackIcon="flask"
                fallbackColor="#9D84B7"
                borderRadius={25}
              />
              <Text style={styles.potionName}>{potion.name}</Text>
              <Text style={styles.potionCount}>×{potion.quantity}</Text>
            </View>
          ))}
          {potions.length === 0 && (
            <Text style={styles.emptyText}>No potions brewed yet. Start brewing!</Text>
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
  cauldronSection: {
    padding: 20,
  },
  cauldron: {
    backgroundColor: 'rgba(157, 132, 183, 0.1)',
    borderRadius: 16,
    padding: 24,
    alignItems: 'center',
    borderWidth: 1,
    borderColor: 'rgba(157, 132, 183, 0.3)',
  },
  ingredientsDisplay: {
    marginTop: 16,
    gap: 8,
    alignItems: 'center',
    minHeight: 60,
  },
  selectedIngredient: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(127, 232, 168, 0.2)',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 8,
    gap: 8,
  },
  selectedIngredientText: {
    color: '#E8DAEF',
    fontSize: 14,
  },
  brewButton: {
    backgroundColor: '#9D84B7',
    paddingHorizontal: 32,
    paddingVertical: 12,
    borderRadius: 12,
    marginTop: 16,
  },
  brewButtonDisabled: {
    opacity: 0.5,
  },
  brewButtonText: {
    color: '#fff',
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
  herbsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
  },
  herbCard: {
    width: '30%',
    aspectRatio: 1,
    backgroundColor: 'rgba(255, 255, 255, 0.05)',
    borderRadius: 12,
    padding: 12,
    alignItems: 'center',
    justifyContent: 'center',
    borderWidth: 1,
    borderColor: 'rgba(157, 132, 183, 0.3)',
  },
  herbCardSelected: {
    borderColor: '#7FE8A8',
    backgroundColor: 'rgba(127, 232, 168, 0.1)',
  },
  herbName: {
    color: '#E8DAEF',
    fontSize: 12,
    textAlign: 'center',
    marginTop: 4,
  },
  herbCount: {
    color: '#9D84B7',
    fontSize: 11,
    marginTop: 2,
  },
  recipeCard: {
    backgroundColor: 'rgba(157, 132, 183, 0.1)',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
  },
  recipeHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    marginBottom: 8,
  },
  recipeName: {
    color: '#E8DAEF',
    fontSize: 18,
    fontWeight: '600',
  },
  recipeDescription: {
    color: '#D7BDE2',
    fontSize: 14,
    marginBottom: 12,
  },
  recipeIngredients: {
    gap: 4,
  },
  recipeIngredient: {
    color: '#9D84B7',
    fontSize: 13,
  },
  potionCard: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(157, 132, 183, 0.1)',
    padding: 16,
    borderRadius: 12,
    marginBottom: 8,
    gap: 12,
  },
  potionName: {
    flex: 1,
    color: '#E8DAEF',
    fontSize: 16,
  },
  potionCount: {
    color: '#9D84B7',
    fontSize: 14,
    fontWeight: '600',
  },
  emptyText: {
    color: '#9D84B7',
    fontSize: 14,
    textAlign: 'center',
    fontStyle: 'italic',
    padding: 20,
  },
});
