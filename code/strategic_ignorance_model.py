"""
Strategic Ignorance in Competitive Markets: Simulation Code
Author: Claude Code
Date: November 2025

This module simulates a duopoly market where firms can choose to acquire
costly information about demand states, but information acquisition affects
their strategic positioning in a non-monotonic way.
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import fsolve, minimize_scalar
from matplotlib import cm
import seaborn as sns

# Set style for publication-quality figures
plt.style.use('seaborn-v0_8-paper')
sns.set_palette("husl")

class StrategicIgnoranceModel:
    """
    A duopoly model where firms choose whether to acquire information about
    demand uncertainty before competing in quantities (Cournot competition).

    Key insight: Information acquisition can be strategically disadvantageous
    because informed firms move first (commitment problem), while ignorant
    firms gain strategic flexibility.
    """

    def __init__(self, alpha=10, beta=1, c=2, theta_H=2, theta_L=0.5, prob_H=0.5, k=0.5):
        """
        Initialize the model parameters.

        Parameters:
        -----------
        alpha : float
            Base demand intercept
        beta : float
            Demand slope parameter
        c : float
            Marginal cost of production
        theta_H : float
            High demand state shock
        theta_L : float
            Low demand state shock
        prob_H : float
            Probability of high demand state
        k : float
            Cost of acquiring information
        """
        self.alpha = alpha
        self.beta = beta
        self.c = c
        self.theta_H = theta_H
        self.theta_L = theta_L
        self.prob_H = prob_H
        self.prob_L = 1 - prob_H
        self.k = k

    def inverse_demand(self, Q, theta):
        """Inverse demand function: P = alpha + theta - beta*Q"""
        return self.alpha + theta - self.beta * Q

    def profit(self, q_i, q_j, theta):
        """Profit for firm i given quantities and demand state"""
        Q = q_i + q_j
        P = self.inverse_demand(Q, theta)
        return (P - self.c) * q_i

    def best_response_informed(self, q_j, theta):
        """Best response for an informed firm given opponent's quantity"""
        numerator = self.alpha + theta - self.c - self.beta * q_j
        denominator = 2 * self.beta
        return max(0, numerator / denominator)

    def best_response_uninformed(self, q_j_H, q_j_L):
        """
        Best response for an uninformed firm given opponent's state-contingent quantities.
        The uninformed firm chooses a single quantity that maximizes expected profit.
        """
        def neg_expected_profit(q_i):
            profit_H = self.profit(q_i, q_j_H, self.theta_H)
            profit_L = self.profit(q_i, q_j_L, self.theta_L)
            return -(self.prob_H * profit_H + self.prob_L * profit_L)

        result = minimize_scalar(neg_expected_profit, bounds=(0, 10), method='bounded')
        return result.x

    def equilibrium_both_informed(self):
        """
        Cournot-Nash equilibrium when both firms are informed.
        Each firm optimizes separately in each state.
        """
        # High state
        q_star_H = (self.alpha + self.theta_H - self.c) / (3 * self.beta)
        # Low state
        q_star_L = (self.alpha + self.theta_L - self.c) / (3 * self.beta)

        profit_H = self.profit(q_star_H, q_star_H, self.theta_H)
        profit_L = self.profit(q_star_L, q_star_L, self.theta_L)

        expected_profit = self.prob_H * profit_H + self.prob_L * profit_L - self.k

        return {
            'q_H': q_star_H,
            'q_L': q_star_L,
            'profit': expected_profit
        }

    def equilibrium_both_uninformed(self):
        """
        Equilibrium when both firms are uninformed.
        Both choose single quantity before observing state.
        """
        expected_theta = self.prob_H * self.theta_H + self.prob_L * self.theta_L
        q_star = (self.alpha + expected_theta - self.c) / (3 * self.beta)

        profit_H = self.profit(q_star, q_star, self.theta_H)
        profit_L = self.profit(q_star, q_star, self.theta_L)

        expected_profit = self.prob_H * profit_H + self.prob_L * profit_L

        return {
            'q': q_star,
            'profit': expected_profit
        }

    def equilibrium_asymmetric(self):
        """
        Asymmetric equilibrium: Firm 1 informed, Firm 2 uninformed.

        Timing:
        1. Firm 1 acquires information and chooses state-contingent quantities
        2. Firm 2 observes Firm 1's strategy and chooses single quantity
        3. State is realized and production occurs

        This is a Stackelberg-like game with information asymmetry.
        """
        def equilibrium_conditions(vars):
            q1_H, q1_L, q2 = vars

            # Firm 1's FOCs (informed, moves first)
            foc1_H = self.alpha + self.theta_H - self.c - 2*self.beta*q1_H - self.beta*q2
            foc1_L = self.alpha + self.theta_L - self.c - 2*self.beta*q1_L - self.beta*q2

            # Firm 2's FOC (uninformed, best responds)
            # Takes expectation over states
            expected_marginal = self.prob_H * (self.alpha + self.theta_H - self.c - self.beta*q1_H - 2*self.beta*q2) + \
                               self.prob_L * (self.alpha + self.theta_L - self.c - self.beta*q1_L - 2*self.beta*q2)

            return [foc1_H, foc1_L, expected_marginal]

        # Initial guess
        x0 = [3, 2, 2.5]
        solution = fsolve(equilibrium_conditions, x0)
        q1_H, q1_L, q2 = solution

        # Calculate profits
        profit1_H = self.profit(q1_H, q2, self.theta_H)
        profit1_L = self.profit(q1_L, q2, self.theta_L)
        profit1 = self.prob_H * profit1_H + self.prob_L * profit1_L - self.k

        profit2_H = self.profit(q2, q1_H, self.theta_H)
        profit2_L = self.profit(q2, q1_L, self.theta_L)
        profit2 = self.prob_H * profit2_H + self.prob_L * profit2_L

        return {
            'q1_H': q1_H,
            'q1_L': q1_L,
            'q2': q2,
            'profit1': profit1,
            'profit2': profit2
        }

    def analyze_equilibria(self):
        """Analyze all possible equilibria and determine equilibrium configuration"""

        # Calculate equilibria
        both_informed = self.equilibrium_both_informed()
        both_uninformed = self.equilibrium_both_uninformed()
        asymmetric = self.equilibrium_asymmetric()

        results = {
            'both_informed': both_informed,
            'both_uninformed': both_uninformed,
            'asymmetric': asymmetric
        }

        # Determine Nash equilibrium in information acquisition game
        # Compare profits to see if deviations are profitable

        # If both acquire info
        profit_II = both_informed['profit']
        profit_IU_informed = asymmetric['profit1']  # Informed firm when opponent uninformed

        # If both don't acquire info
        profit_UU = both_uninformed['profit']
        profit_UI_uninformed = asymmetric['profit2']  # Uninformed firm when opponent informed

        # Check Nash equilibrium conditions
        both_informed_NE = (profit_II >= profit_UI_uninformed)
        both_uninformed_NE = (profit_UU >= profit_IU_informed - self.k)  # Account for cost of acquiring info
        asymmetric_NE = (profit_IU_informed >= profit_II) and (profit_UI_uninformed >= profit_UU)

        equilibrium_type = None
        if both_informed_NE:
            equilibrium_type = 'both_informed'
        elif both_uninformed_NE:
            equilibrium_type = 'both_uninformed'
        elif asymmetric_NE:
            equilibrium_type = 'asymmetric'
        else:
            # Check which is most likely (mixed strategy region)
            equilibrium_type = 'mixed_strategy_region'

        results['equilibrium_type'] = equilibrium_type
        results['profit_comparison'] = {
            'II': profit_II,
            'UU': profit_UU,
            'IU_informed': profit_IU_informed,
            'UI_uninformed': profit_UI_uninformed
        }

        return results


def generate_comparative_statics():
    """
    Generate comparative statics by varying information cost k
    """
    k_values = np.linspace(0.01, 2.0, 50)

    profits_II = []
    profits_UU = []
    profits_IU_informed = []
    profits_UI_uninformed = []
    equilibrium_types = []

    for k in k_values:
        model = StrategicIgnoranceModel(k=k)
        results = model.analyze_equilibria()

        profits_II.append(results['profit_comparison']['II'])
        profits_UU.append(results['profit_comparison']['UU'])
        profits_IU_informed.append(results['profit_comparison']['IU_informed'])
        profits_UI_uninformed.append(results['profit_comparison']['UI_uninformed'])
        equilibrium_types.append(results['equilibrium_type'])

    return {
        'k_values': k_values,
        'profits_II': np.array(profits_II),
        'profits_UU': np.array(profits_UU),
        'profits_IU_informed': np.array(profits_IU_informed),
        'profits_UI_uninformed': np.array(profits_UI_uninformed),
        'equilibrium_types': equilibrium_types
    }


def generate_uncertainty_analysis():
    """
    Analyze how demand uncertainty affects strategic ignorance
    """
    uncertainty_levels = np.linspace(0.1, 3.0, 30)

    profits_uninformed = []
    profits_informed = []
    value_of_ignorance = []

    base_model = StrategicIgnoranceModel()

    for uncertainty in uncertainty_levels:
        # Symmetric uncertainty around mean
        theta_mean = (base_model.theta_H + base_model.theta_L) / 2
        theta_H = theta_mean + uncertainty
        theta_L = theta_mean - uncertainty

        model = StrategicIgnoranceModel(theta_H=theta_H, theta_L=theta_L, k=0.3)
        results = model.analyze_equilibria()

        # In asymmetric equilibrium, uninformed firm's profit
        profit_uninformed = results['profit_comparison']['UI_uninformed']
        # Informed firm's profit (accounting for information cost)
        profit_informed = results['profit_comparison']['IU_informed']

        profits_uninformed.append(profit_uninformed)
        profits_informed.append(profit_informed)
        value_of_ignorance.append(profit_uninformed - profit_informed)

    return {
        'uncertainty': uncertainty_levels,
        'profits_uninformed': np.array(profits_uninformed),
        'profits_informed': np.array(profits_informed),
        'value_of_ignorance': np.array(value_of_ignorance)
    }


def plot_main_results():
    """Generate main figures for the paper"""

    # Figure 1: Equilibrium profits vs information cost
    print("Generating Figure 1: Comparative statics with information cost...")
    cs_results = generate_comparative_statics()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

    # Panel A: Profit levels
    ax1.plot(cs_results['k_values'], cs_results['profits_II'],
             label='Both Informed', linewidth=2, linestyle='--')
    ax1.plot(cs_results['k_values'], cs_results['profits_UU'],
             label='Both Uninformed', linewidth=2)
    ax1.plot(cs_results['k_values'], cs_results['profits_IU_informed'],
             label='Informed (Asymmetric)', linewidth=2, linestyle='-.')
    ax1.plot(cs_results['k_values'], cs_results['profits_UI_uninformed'],
             label='Uninformed (Asymmetric)', linewidth=2, linestyle=':')

    ax1.set_xlabel('Information Cost (k)', fontsize=11)
    ax1.set_ylabel('Expected Profit', fontsize=11)
    ax1.set_title('Panel A: Equilibrium Profits', fontsize=12, fontweight='bold')
    ax1.legend(frameon=True, fontsize=9)
    ax1.grid(True, alpha=0.3)

    # Panel B: Value of ignorance
    value_of_ignorance = cs_results['profits_UI_uninformed'] - cs_results['profits_IU_informed']
    ax2.plot(cs_results['k_values'], value_of_ignorance, linewidth=2.5, color='darkred')
    ax2.axhline(y=0, color='black', linestyle='--', alpha=0.5)
    ax2.fill_between(cs_results['k_values'], 0, value_of_ignorance,
                      where=(value_of_ignorance > 0), alpha=0.3, color='green',
                      label='Ignorance Preferred')
    ax2.fill_between(cs_results['k_values'], 0, value_of_ignorance,
                      where=(value_of_ignorance < 0), alpha=0.3, color='red',
                      label='Information Preferred')

    ax2.set_xlabel('Information Cost (k)', fontsize=11)
    ax2.set_ylabel('Value of Ignorance (π$_{UI}$ - π$_{IU}$)', fontsize=11)
    ax2.set_title('Panel B: Strategic Value of Ignorance', fontsize=12, fontweight='bold')
    ax2.legend(frameon=True, fontsize=9)
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('output/figure1_comparative_statics.png', dpi=300, bbox_inches='tight')
    plt.close()

    # Figure 2: Uncertainty analysis
    print("Generating Figure 2: Effect of demand uncertainty...")
    unc_results = generate_uncertainty_analysis()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

    # Panel A: Profit comparison
    ax1.plot(unc_results['uncertainty'], unc_results['profits_uninformed'],
             label='Uninformed Firm', linewidth=2.5, color='navy')
    ax1.plot(unc_results['uncertainty'], unc_results['profits_informed'],
             label='Informed Firm', linewidth=2.5, color='darkgreen')

    ax1.set_xlabel('Demand Uncertainty (θ$_H$ - θ$_L$)', fontsize=11)
    ax1.set_ylabel('Expected Profit', fontsize=11)
    ax1.set_title('Panel A: Profits vs. Uncertainty', fontsize=12, fontweight='bold')
    ax1.legend(frameon=True, fontsize=10)
    ax1.grid(True, alpha=0.3)

    # Panel B: Value of ignorance
    ax2.plot(unc_results['uncertainty'], unc_results['value_of_ignorance'],
             linewidth=2.5, color='purple')
    ax2.axhline(y=0, color='black', linestyle='--', alpha=0.5)
    ax2.fill_between(unc_results['uncertainty'], 0, unc_results['value_of_ignorance'],
                      alpha=0.3, color='purple')

    ax2.set_xlabel('Demand Uncertainty (θ$_H$ - θ$_L$)', fontsize=11)
    ax2.set_ylabel('Value of Ignorance', fontsize=11)
    ax2.set_title('Panel B: Strategic Ignorance Premium', fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('output/figure2_uncertainty_effects.png', dpi=300, bbox_inches='tight')
    plt.close()

    # Figure 3: Equilibrium regions
    print("Generating Figure 3: Equilibrium regions...")

    # Vary both information cost and uncertainty
    k_range = np.linspace(0.05, 1.5, 40)
    uncertainty_range = np.linspace(0.2, 2.5, 40)

    K, U = np.meshgrid(k_range, uncertainty_range)
    equilibrium_map = np.zeros_like(K)

    for i, unc in enumerate(uncertainty_range):
        for j, k in enumerate(k_range):
            theta_mean = 1.25
            theta_H = theta_mean + unc
            theta_L = theta_mean - unc

            model = StrategicIgnoranceModel(theta_H=theta_H, theta_L=theta_L, k=k)
            results = model.analyze_equilibria()

            # Classify equilibrium
            if results['equilibrium_type'] == 'both_uninformed':
                equilibrium_map[i, j] = 0
            elif results['equilibrium_type'] == 'asymmetric':
                equilibrium_map[i, j] = 1
            elif results['equilibrium_type'] == 'both_informed':
                equilibrium_map[i, j] = 2
            else:
                equilibrium_map[i, j] = 1.5

    fig, ax = plt.subplots(figsize=(8, 6))

    # Create contour plot
    levels = [0, 0.5, 1.5, 2.5]
    colors = ['#2E86AB', '#A23B72', '#F18F01']
    contour = ax.contourf(K, U, equilibrium_map, levels=levels, colors=colors, alpha=0.7)

    # Add contour lines
    ax.contour(K, U, equilibrium_map, levels=[0.5, 1.5], colors='black',
               linewidths=1.5, linestyles='--')

    # Custom legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=colors[0], label='Both Uninformed'),
        Patch(facecolor=colors[1], label='Asymmetric (Strategic Ignorance)'),
        Patch(facecolor=colors[2], label='Both Informed')
    ]
    ax.legend(handles=legend_elements, loc='upper right', frameon=True, fontsize=10)

    ax.set_xlabel('Information Cost (k)', fontsize=12)
    ax.set_ylabel('Demand Uncertainty (θ$_H$ - θ$_L$)', fontsize=12)
    ax.set_title('Equilibrium Regions in Parameter Space', fontsize=13, fontweight='bold')
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig('output/figure3_equilibrium_regions.png', dpi=300, bbox_inches='tight')
    plt.close()

    print("All figures generated successfully!")


def generate_numerical_example():
    """Generate numerical example for the paper"""

    model = StrategicIgnoranceModel(alpha=10, beta=1, c=2,
                                   theta_H=2, theta_L=0.5,
                                   prob_H=0.5, k=0.3)

    results = model.analyze_equilibria()

    print("\n" + "="*70)
    print("NUMERICAL EXAMPLE: STRATEGIC IGNORANCE IN DUOPOLY")
    print("="*70)
    print("\nModel Parameters:")
    print(f"  Demand intercept (α): {model.alpha}")
    print(f"  Demand slope (β): {model.beta}")
    print(f"  Marginal cost (c): {model.c}")
    print(f"  High demand state (θ_H): {model.theta_H}")
    print(f"  Low demand state (θ_L): {model.theta_L}")
    print(f"  Probability of high state: {model.prob_H}")
    print(f"  Information cost (k): {model.k}")

    print("\n" + "-"*70)
    print("EQUILIBRIUM OUTCOMES:")
    print("-"*70)

    print("\n1. Both Firms Informed:")
    print(f"   Quantity in high state: {results['both_informed']['q_H']:.3f}")
    print(f"   Quantity in low state: {results['both_informed']['q_L']:.3f}")
    print(f"   Expected profit per firm: {results['both_informed']['profit']:.3f}")

    print("\n2. Both Firms Uninformed:")
    print(f"   Quantity (state-independent): {results['both_uninformed']['q']:.3f}")
    print(f"   Expected profit per firm: {results['both_uninformed']['profit']:.3f}")

    print("\n3. Asymmetric Information (Firm 1 Informed, Firm 2 Uninformed):")
    print(f"   Firm 1 quantity in high state: {results['asymmetric']['q1_H']:.3f}")
    print(f"   Firm 1 quantity in low state: {results['asymmetric']['q1_L']:.3f}")
    print(f"   Firm 2 quantity (state-independent): {results['asymmetric']['q2']:.3f}")
    print(f"   Firm 1 expected profit (informed): {results['asymmetric']['profit1']:.3f}")
    print(f"   Firm 2 expected profit (uninformed): {results['asymmetric']['profit2']:.3f}")

    print("\n" + "-"*70)
    print("STRATEGIC ANALYSIS:")
    print("-"*70)
    print(f"\nEquilibrium Type: {results['equilibrium_type'].upper().replace('_', ' ')}")

    profit_diff = results['asymmetric']['profit2'] - results['asymmetric']['profit1']
    print(f"\nValue of Strategic Ignorance: {profit_diff:.3f}")

    if profit_diff > 0:
        print("  → UNINFORMED FIRM EARNS MORE than informed firm!")
        print("  → Strategic ignorance provides competitive advantage")
    else:
        print("  → Informed firm earns more (information remains valuable)")

    print("\n" + "="*70 + "\n")

    return results


if __name__ == "__main__":
    print("Strategic Ignorance in Competitive Markets")
    print("Simulation Code - Claude Code (2025)\n")

    # Generate numerical example
    generate_numerical_example()

    # Generate all figures
    plot_main_results()

    print("\nSimulation complete! Check the output/ folder for figures.")
