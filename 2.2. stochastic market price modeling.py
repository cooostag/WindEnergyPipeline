import numpy as np
import pandas as pd
from ForwardCurveConstruction import *
import matplotlib.pyplot as plt
from PPAs import *



tenors = ["Oct-26", "Nov-26", "Dec-26", "Cal-27"]

futures = [
    Oct26_Fut_Price,
    Nov26_Fut_Price,
    Dec26_Fut_Price,
    Cal27_Fut_Price
]

#volatilty
vols = {
    "Oct-26": 0.40,
    "Nov-26": 0.40,
    "Dec-26": 0.40,
    "Cal-27": 0.25
}

#reversion mean speed
kappa = {
    "Oct-26": 2.0,
    "Nov-26": 2.0,
    "Dec-26": 2.0,
    "Cal-27": 0.5,
}

# correlation matrix: specify how the tenor's daily shocks move together

correlation = np.array([
    [1.00, 0.85, 0.75, 0.50],
    [0.85, 1.00, 0.85, 0.55],
    [0.75, 0.85, 1.00, 0.60],
    [0.50, 0.55, 0.60, 1.00],
])

#values from previous snapshot of prices on day  01.10.2026
initial_prices = {
    "Oct-26": 163.87,
    "Nov-26": 171.47,
    "Dec-26": 166.41,
    "Cal-27": 129.97,
}

mean_reversion_levels = initial_prices.copy()

L = np.linalg.cholesky(correlation)  #Cholesky decomposition of the correlation matrix

#shocks creation of size 4 terms for the 4 tenors, each shock is a standard normal random variable
epsilon = np.random.normal(size=4) #will be calculated new for every simulation day

#Matrix multiplication of the Cholesky factor and the shocks to get correlated shocks
#in business terms: the shocks are random, but the effect of a shock on tenor Oct will have impact on other
#   tenors and needs to be model in z

z = L @ epsilon

keys = list (initial_prices)
#mean reversion level of in log-price shape
mu = np.log([initial_prices[key] for key in keys])

#initialize a current price vector with the initial prices
current_log_prices = mu.copy()

#create a volatility vector with the volatilities for each tenor and a mean reversion speed vector
vols_vector = np.array([vols[key] for key in keys])
kappa_vector = np.array([kappa[key] for key in keys])
initial_prices_vector = np.array([initial_prices[key] for key in keys])

#create an index for the simulation loop -> needs to start from price date manually captured as a snapshot right now the 02.10.26
index_pd = pd.date_range(start= Oct26_Fut_Price.start_date, end= Cal27_Fut_Price.end_date, freq = "D") # this is hard coded at the moment, should be parametrized by creation of a structure with the FUT used

T = len(index_pd) # this implies that weekend and bank holidays are treated like trading days but calendar managing is currently out of the scope of this project
dt= 1/T

#start scenarios generation


@dataclass
class ForwardPriceScenario:
    data : pd.DataFrame
    scenario_id: int

n_scenarios = 100
scenarios_list = []

for n in range(n_scenarios):

    #initialize a list len (keys) prices and length T
    simulated_prices = np.zeros((T , len(keys)))
    simulated_log_prices = np.zeros((T , len(keys)))


    #price at t=0 is the initial price
    simulated_prices[0] = initial_prices_vector.copy()
    simulated_log_prices[0] = current_log_prices

    for t in range(T -1):

        current_log_prices= simulated_log_prices[t]

        #create a random shock for each tenor, correlated with the other tenors
        epsilon = np.random.normal(size=len(keys))
        z_t = L @ epsilon #cholesky decomposition to get correlated shocks

        simulated_log_prices[t + 1] = mu + (current_log_prices -mu) * np.exp(-kappa_vector*dt) + vols_vector * np.sqrt((1-np.exp(-2*kappa_vector*dt))/(2*kappa_vector))*z_t
        simulated_prices[t + 1] = np.exp(simulated_log_prices[t + 1])


    #create a dataframe with the simulated prices and plot them, add timestamp as dates

    df_ = pd.DataFrame(simulated_prices, index = index_pd, columns = keys) #keys is hard coded at the moment

    # Replace simulated prices with NaN after each tenor's delivery end date
    for tenor, future in zip(keys, futures):
        delivery_end = pd.Timestamp(future.end_date)

        df_.loc[df_.index > delivery_end, tenor] = np.nan

    scenarios_list.append(ForwardPriceScenario(data = df_ , scenario_id = n+1))
    #end the function / for cycle here


#plotting the last scenario- just for reference
df_.plot(
    figsize=(12, 6),
    marker=".",
    markersize=2
)

plt.xlabel("Simulation date")
plt.ylabel("Forward price")
plt.title("Simulated Forward Prices")
plt.legend(title="Tenor")
plt.grid(True)
plt.show()


#### SECTION END, scenarios generation with monte carlo approach #####
#TODO: writhe the above section in form of functions so that it can be imported in another file and move the next session to new file


#### SECTION BEGIN, valuation of PPA with different scenarios####

#generate a new df with a monthly averaged daily generation
# these are MWh produced by a single turbine 3MW in Hmaburg and computed once by using the average wind speed / wind distribution for those months and the same geneariton model as used previosuly in this project
generation_literature_hamburg ={
    "Oct-26": 529.0,
    "Nov-26": 624.0,
    "Dec-26": 737.0,
    "Jan-27": 737.0,
    "Feb-27": 645.0,
    "Mar-27": 645.0,
    "Apr-27": 512.0,
    "May-27": 460.0,
    "Jun-27": 379.0,
    "Jul-27": 368.0,
    "Aug-27": 345.0,
    "Sep-27": 379.0,
    "Oct-27": 529.0,
    "Nov-27": 624.0,
    "Dec-27": 737.0
}

PPA_contract_2 = FixedPricePPA_asProduced (
    ppa_id="PPA002",
    project_name="Hamburg1",
    project_location="DE-LU",
    project_capacity_numberAssets=1,
    ppa_start_date="2026-09-01",
    ppa_end_date="2026-23-31",
    offtaker_name="Offtaker1",
    offtaker_credit_rating="AAA",
    price_mwh=120.0, #PPA price negotiated some 1/2 years ago valid till end of 27.
    direction_type="sell",
    direction_multiplier=int(1)
)

#this will go inside a for cycle
#create  a df with same index as the one of the forward curve and then daily generation equal to average on day of the monnth of above total prod
single_scenario_valuation_df = pd.DataFrame(index = index_pd)

# Convert each date in the index to the same format as the dictionary keys
month_keys = single_scenario_valuation_df.index.strftime("%b-%y")

# Map monthly production and divide by number of calendar days
single_scenario_valuation_df["daily energy prod [MWh]"] = (
    month_keys.map(generation_literature_hamburg)
    / single_scenario_valuation_df.index.days_in_month
)

single_scenario_valuation_df["PPA price [€/MWh]"] = PPA_contract_2.price_mwh
single_scenario_valuation_df["Revenue [€]"] = single_scenario_valuation_df["PPA price [€/MWh]"]*single_scenario_valuation_df ["daily energy prod [MWh]"]


#now compute realized P&L
PL_df = pd.DataFrame()

PL_df ["Delivery Month"] = list(generation_literature_hamburg.keys())

#realized PandL = generation till today * (price PPA-price power  month)
today = pd.Timestamp.today().normalize()
month_start = today.replace(day=1)

current_month_generation = single_scenario_valuation_df.loc[
    (single_scenario_valuation_df.index >= month_start) &
    (single_scenario_valuation_df.index <= today),
    "daily energy prod [MWh]"
].sum()


print ("t")

#sum generation till today in single scenario valuation
#want to write a cycle that assigns a value to a new column of the df depending on the monht of todays date




#single_scenario_valuation_df ["P&L"] =  PPA_contract_2.direction_multiplier*(single_scenario_valuation_df["PPA_price [€/MWh]"] - single_scenario_valuation_df["PRICE HERE"]) * single_scenario_valuation_df["power_output"]


