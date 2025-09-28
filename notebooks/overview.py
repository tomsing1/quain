# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "anthropic==0.68.1",
#     "fastexcel==0.16.0",
#     "marimo",
#     "pandas==2.3.2",
#     "polars==1.33.1",
#     "pyarrow==21.0.0",
# ]
# ///

import marimo

__generated_with = "0.16.2"
app = marimo.App(width="medium")

with app.setup:
    import fastexcel
    import marimo as mo
    import polars as pl


@app.cell
def _():
    mo.md(
        r"""## Novel App knock-in mouse model shows key features of amyloid pathology and reveals profound metabolic dysregulation of microglia."""
    )
    return


@app.cell
def _():
    mo.md(
        r"""
    The paper by 
    [Xia et al, Molecular Neurodegeneration, 2022](https://europepmc.org/article/MED/35690868#id584378) reports LC/MS measurements for numerous metabolites and lipids, measured in mouse microglia.

    ## Measurement data for each analyte

    #### Tables S5 and S7 are available in two excel files.

    - [Supplementary table S5: microglia baseline abundance](https://europepmc.org/articles/PMC9188195/bin/13024_2022_547_MOESM13_ESM.xlsx) 
    - [Supplementary table S7: methoxy04-microglia baseline abundance](https://europepmc.org/articles/PMC9188195/bin/13024_2022_547_MOESM15_ESM.xlsx)

    These files are available in the `staging` directory of this repository.
    """
    )
    return


@app.cell
def _():
    mo.md(r"""The excel files each contain multiple worksheets:""")
    return


@app.cell
def _():
    abundance_file = "staging/13024_2022_547_MOESM13_ESM.xlsx"
    sheet_names: list[str] = fastexcel.read_excel(abundance_file).sheet_names

    sheet_names
    return abundance_file, sheet_names


@app.cell
def _():
    mo.md(
        r"""
    Let's take a look at first first file.

    ### Sample annotations

    The first worksheet contains one row for each animal. (Each animal in this study only contributed a single sample). The columns include propoerties such as `genotype`, `sex` and `batch`.
    """
    )
    return


@app.cell
def _(abundance_file, sheet_names: list[str]):
    pl.read_excel(abundance_file, sheet_name=sheet_names[0])
    return


@app.cell
def _():
    mo.md(
        r"""
    ### Feature Annotations

    This worksheet contains 176 rows, one for each measured analyte, including internal standards that were used to calculate the `area_ratio` (see below). There is a `feature_id` column, as well as a shorter `compontent_name`. 

    One `component_name` is duplicated, and it seems that this lipid has been measured twice, once using `positive` and once using `negative` ionization modes. Neither of them has an internal standard assigned to it.
    """
    )
    return


@app.cell
def _(abundance_file, sheet_names: list[str]):
    pl.read_excel(abundance_file, sheet_name=sheet_names[1]).filter(
        pl.col("component_name").is_duplicated()
    )
    return


@app.cell
def _():
    mo.md(
        r"""25 of the analytes do *not* have internal standards assigned to them (including the analyte with the duplicated component name), and hence no peak area ratios (see below) are available for them."""
    )
    return


@app.cell
def _(abundance_file, sheet_names: list[str]):
    pl.read_excel(abundance_file, sheet_name=sheet_names[1]).filter(
        pl.col("assigned_internal_standard").is_null()
    ).sort("component_name")
    return


@app.cell
def _():
    mo.md(
        r"""
    ### Peak area

    This worksheet provides the raw measurements, e.g. the peak intensities for each analyte in each sample, for both endogenous analytes and internal standards. The table is in wide format, e.g. there is a separate column with measurements for each sample.

    There are 176 rows, one for each annotated analyte.
    """
    )
    return


@app.cell
def _(abundance_file, sheet_names: list[str]):
    pl.read_excel(abundance_file, sheet_name=sheet_names[1]).sort("component_name")
    return


@app.cell
def _():
    mo.md(
        r"""
    ### Peak area ratio

    Finally, the last worksheet contains normalized measurements, e.g. after subtracting the log2 area ratio of the assigned internal standard from the measurement of the endogenous analytes. This is the data we would use for downstream analysis, e.g. differential abundance analysis. It is also a wide table, with two annotations columns (`feature_id` and `component_name`) and one column for each sample.

    There are 151 rows, e.g. some of the raw measurements (included in the previous worksheet) are not included in this table, either because they
    """
    )
    return


@app.cell
def _(abundance_file, sheet_names: list[str]):
    df = pl.read_excel(abundance_file, sheet_name=sheet_names[3]).sort(
        "component_name"
    )
    df
    return (df,)


@app.cell
def _():
    mo.md(
        r"""Some analytes were not detected in all samples, e.g. there are null values in the table."""
    )
    return


@app.cell
def _(df):
    df.select(
        pl.col("component_name"),
        pl.sum_horizontal([pl.col(col).is_null() for col in df.columns]).alias(
            "null_count"
        ),
    ).sort("null_count", descending=True)
    return


@app.cell
def _():
    mo.md(
        r"""We can convert it into a [tidy DataFrame](https://r4ds.had.co.nz/tidy-data.html) with the `unipivot` method:"""
    )
    return


@app.cell
def _(abundance_file, sheet_names: list[str]):
    peak_area_ratio_long: pl.DataFrame = (
        pl.read_excel(abundance_file, sheet_name=sheet_names[3])
        .unpivot(
            index=["feature_id", "component_name"],
            variable_name="sample_id",
            value_name="peak_area_ratio",
        )
        .sort(["component_name", "sample_id"])
    )

    peak_area_ratio_long
    return


@app.cell
def _():
    mo.md(
        r"""
    ## Results of group-wise comparisons

    #### Tables S6 and S8 contain the results of differential abundance analyses.

    - [Supplementary table S6: microglia differential expression analysis](https://europepmc.org/articles/PMC9188195/bin/13024_2022_547_MOESM14_ESM.xlsx) 
    - [Supplementary table S8: methoxy04-microglia differential expression analysis](https://europepmc.org/articles/PMC9188195/bin/13024_2022_547_MOESM16_ESM.xlsx)

    These files are available in the `staging` directory of this repository.
    Lets take a look at the first file; there are multiple worksheets, three of which provide results for different group-wise comparisons (contrasts).
    """
    )
    return


@app.cell
def _():
    stats_file = "staging/13024_2022_547_MOESM14_ESM.xlsx"
    sheet_names_stats: list[str] = fastexcel.read_excel(stats_file).sheet_names

    sheet_names_stats
    return sheet_names_stats, stats_file


@app.cell
def _():
    mo.md(
        r"""Each of the result tables has the same schema, with one result for each analyte (`feature_id`). Results are available for 146 of the 151 analytes with normalized measurements, e.g. 5 analytes were excluded from the analysis (most likely because they had too many missing values)."""
    )
    return


@app.cell
def _(sheet_names_stats: list[str], stats_file):
    pl.read_excel(stats_file, sheet_name=sheet_names_stats[1])
    return


if __name__ == "__main__":
    app.run()
